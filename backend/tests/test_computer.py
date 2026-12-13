import pytest

from app.computer import _approval_reason, _coord, _normalize_key


def test_normalized_coordinates_scale_to_screen():
    assert _coord(0, 1920) == 0
    assert _coord(999, 1920) == 1919
    assert _coord(500, 1080) == 540


def test_coordinates_outside_model_range_are_rejected():
    with pytest.raises(ValueError):
        _coord(1000, 1920)


def test_consequential_intent_requires_confirmation():
    assert "send" in _approval_reason("click", {"intent": "Click Send to send this message"})
    assert _approval_reason("click", {"intent": "Move cursor over the app icon"}) is None


def test_model_safety_confirmation_is_honored():
    reason = _approval_reason("click", {
        "intent": "Click continue",
        "safety_decision": {"decision": "require_confirmation", "explanation": "This changes account settings"},
    })
    assert reason == "This changes account settings"


def test_gemini_windows_key_aliases_are_normalized():
    assert _normalize_key("super") == "winleft"
    assert _normalize_key("meta") == "winleft"
    assert _normalize_key("windows") == "winleft"
    assert _normalize_key("ArrowLeft") == "left"
