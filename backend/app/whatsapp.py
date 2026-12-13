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


async def whatsapp_status():
    page = await open_whatsapp()
    try:
        await page.locator("#pane-side").wait_for(timeout=2500)
        return {"status": "logged_in", "message": "WhatsApp Web is connected."}
    except Exception:
        return {"status": "needs_qr_login", "message": "Scan the QR code in the WhatsApp Web window."}


async def _open_chat(contact: str):
    if not isinstance(contact, str) or not contact.strip() or len(contact) > 120:
        raise ValueError("Enter a valid contact name or phone number.")
    page = await open_whatsapp()
    try:
        await page.locator("#pane-side").wait_for(timeout=15000)
    except Exception as exc:
        raise RuntimeError("WhatsApp is not logged in. Scan the QR code, then try again.") from exc

    search = page.locator('div[contenteditable="true"][data-tab="3"]').first
    if await search.count() == 0:
        search = page.locator('div[contenteditable="true"][role="textbox"]').first
    if await search.count() == 0:
        raise RuntimeError("WhatsApp search field was not found; the interface may have changed.")
    await search.click()
    await search.fill(contact.strip())
    await page.wait_for_timeout(1200)
    result = page.get_by_text(contact.strip(), exact=True).first
    try:
        await result.wait_for(state="visible", timeout=7000)
        await result.click()
    except Exception as exc:
        raise RuntimeError(f"Could not find a visible WhatsApp chat for '{contact}'.") from exc
    await page.wait_for_timeout(500)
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
    composer = page.locator('footer div[contenteditable="true"][data-tab="10"]').first
    if await composer.count() == 0:
        composer = page.locator('footer div[contenteditable="true"][role="textbox"]').first
    if await composer.count() == 0:
        raise RuntimeError("WhatsApp message box was not found; the interface may have changed.")
    await composer.fill(message)
    send_button = page.locator('button[aria-label="Send"]').last
    if await send_button.count():
        await send_button.click()
    else:
        await composer.press("Enter")
    await page.wait_for_timeout(700)
    return f"WhatsApp Web submitted the message to '{contact}'."
