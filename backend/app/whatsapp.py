"""Persistent, user-controlled WhatsApp Web automation.

The user scans the QR code themselves. Sending is called only after a separate
approval that displays the exact recipient and message.
"""
from pathlib import Path
from playwright.async_api import async_playwright

PROFILE_DIR = Path(__file__).resolve().parents[1] / "data" / "whatsapp-profile"
_playwright = None
_context = None
_page = None


async def open_whatsapp():
    global _playwright, _context, _page
    if _context is None:
        PROFILE_DIR.mkdir(parents=True, exist_ok=True)
        _playwright = await async_playwright().start()
        _context = await _playwright.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_DIR),
            headless=False,
            viewport={"width": 1280, "height": 900},
            args=["--disable-notifications"],
        )
    pages = _context.pages
    _page = pages[0] if pages else await _context.new_page()
    if "web.whatsapp.com" not in (_page.url or ""):
        await _page.goto("https://web.whatsapp.com", wait_until="domcontentloaded")
    return _page


async def _logged_in(page) -> bool:
    # WhatsApp's internal test IDs and data-tab values change periodically.
    # The chat-list pane is a more useful login signal than a single selector.
    for selector in ("#pane-side", "#side", '[data-testid="chat-list"]'):
        try:
            if await page.locator(selector).first.is_visible(timeout=1200):
                return True
        except Exception:
            pass
    return False


async def whatsapp_status():
    page = await open_whatsapp()
    try:
        await page.wait_for_timeout(1200)
        if await _logged_in(page):
            return {"status": "logged_in", "message": "WhatsApp Web is connected."}
        return {"status": "needs_qr_login", "message": "Scan the QR code in the WhatsApp Web window, wait for your chats to load, then try again."}
    except Exception as exc:
        return {"status": "error", "message": f"Could not check WhatsApp Web: {exc}"}


async def _find_search_box(page):
    # Prefer the sidebar so we never mistake the message composer for search.
    sidebar_selectors = (
        '#side div[contenteditable="true"]',
        '#pane-side div[contenteditable="true"]',
        '[data-testid="chat-list"] div[contenteditable="true"]',
        'div[contenteditable="true"][data-tab="3"]',
        '[aria-label*="Search" i][contenteditable="true"]',
    )
    for selector in sidebar_selectors:
        loc = page.locator(selector).first
        try:
            if await loc.count() and await loc.is_visible():
                return loc
        except Exception:
            pass

    # Some WhatsApp Web builds collapse the search input behind a search button.
    for selector in (
        'button[aria-label*="Search" i]',
        '[role="button"][aria-label*="Search" i]',
        '[data-testid*="search"]',
    ):
        loc = page.locator(selector).first
        try:
            if await loc.count() and await loc.is_visible():
                await loc.click(timeout=1500)
                await page.wait_for_timeout(300)
                for candidate in sidebar_selectors:
                    box = page.locator(candidate).first
                    if await box.count() and await box.is_visible():
                        return box
        except Exception:
            pass

    # Last fallback: inspect visible editable fields outside the conversation.
    candidates = page.locator('div[contenteditable="true"]')
    try:
        count = await candidates.count()
        for i in range(min(count, 20)):
            candidate = candidates.nth(i)
            if not await candidate.is_visible():
                continue
            try:
                in_footer = await candidate.evaluate("(el) => !!el.closest('footer')")
            except Exception:
                in_footer = False
            if not in_footer:
                label = (await candidate.get_attribute("aria-label") or "").lower()
                placeholder = (await candidate.get_attribute("data-placeholder") or "").lower()
                if "search" in label or "search" in placeholder:
                    return candidate
    except Exception:
        pass
    raise RuntimeError("WhatsApp search field was not found. Update WhatsApp Web in the browser or report this selector diagnostic.")


async def _open_chat(contact: str):
    if not isinstance(contact, str) or not contact.strip() or len(contact) > 120:
        raise ValueError("Enter a valid contact name or phone number.")
    page = await open_whatsapp()
    try:
        await page.locator("#pane-side, #side, [data-testid='chat-list']").first.wait_for(timeout=15000)
    except Exception as exc:
        raise RuntimeError("WhatsApp is not logged in. Scan the QR code, wait until your chat list appears, then try again.") from exc

    search = await _find_search_box(page)
    await search.click()
    await search.fill(contact.strip())
    await page.wait_for_timeout(1000)

    result = page.locator("#pane-side, #side").get_by_text(contact.strip(), exact=True).first
    try:
        await result.wait_for(state="visible", timeout=7000)
        await result.click()
    except Exception as exc:
        raise RuntimeError(f"Could not find a visible WhatsApp chat for '{contact}'. Check the spelling or use the contact's full phone number.") from exc

    await page.wait_for_timeout(700)
    header = page.locator("#main header").first
    try:
        header_text = (await header.inner_text(timeout=3000)).strip()
    except Exception:
        header_text = ""
    if contact.strip().casefold() not in header_text.casefold():
        raise RuntimeError(
            f"Could not verify that the opened chat is '{contact}'. No message was sent. "
            f"WhatsApp showed: {header_text[:160] or 'an unreadable chat header'}."
        )
    return page


async def read_chat(contact: str, limit: int = 20):
    page = await _open_chat(contact)
    messages = page.locator('[data-testid="msg-container"]')
    count = await messages.count()
    output = []
    start = max(0, count - min(max(limit, 1), 50))
    for index in range(start, count):
        value = (await messages.nth(index).inner_text()).strip()
        if value:
            output.append(value[:2000])
    return {"contact": contact, "messages": output}


async def send_message(contact: str, message: str):
    if not isinstance(message, str) or not message.strip() or len(message) > 4000:
        raise ValueError("Message must contain 1–4000 characters.")
    page = await _open_chat(contact)
    composer_selectors = (
        '#main footer div[contenteditable="true"]',
        '#main [contenteditable="true"][data-tab="10"]',
        '#main [contenteditable="true"][role="textbox"]',
    )
    composer = None
    for selector in composer_selectors:
        candidate = page.locator(selector).last
        try:
            if await candidate.count() and await candidate.is_visible():
                composer = candidate
                break
        except Exception:
            pass
    if composer is None:
        raise RuntimeError("WhatsApp message box was not found. No message was sent; the interface may have changed.")

    await composer.fill(message)
    send_button = page.locator('#main button[aria-label="Send"], #main [data-testid="send"]').last
    if await send_button.count() and await send_button.is_visible():
        await send_button.click()
    else:
        await composer.press("Enter")
    await page.wait_for_timeout(900)

    # Confirm that WhatsApp rendered the submitted text in the open conversation.
    sent = page.locator('#main [data-testid="msg-container"]').filter(has_text=message).last
    try:
        await sent.wait_for(state="visible", timeout=4000)
    except Exception as exc:
        raise RuntimeError("WhatsApp did not confirm the message in the conversation. Check the chat before retrying to avoid sending a duplicate.") from exc
    return f"WhatsApp shows the message in the conversation with '{contact}'."
