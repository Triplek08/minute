"""Checks that the screens the app shows are the supplied design, unchanged."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = (ROOT / "design" / "Minute_UI_reference.html").read_text(encoding="utf-8")
PAGE = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
SCRIPT = (ROOT / "frontend" / "minute.js").read_text(encoding="utf-8")

# The reference file holds the three screens one after another.
SCREENS = {
    "Food Delivery Time Estimator": "estimator",
    "Route Breakdown": "route",
    "Timing Factors": "timing",
}


def reference_screen(title_part: str) -> str:
    pages = [page for page in re.split(r"(?m)^(?=<!-- Minute — )", REFERENCE) if page.strip()]
    return next(page for page in pages if title_part in page.splitlines()[0])


def screen_markup(page: str) -> str:
    """Everything inside <body>, without the prototype's own script."""
    body = re.search(r"<body[^>]*>(.*)</body>", page, re.S).group(1)
    return re.sub(r"<script>.*?</script>", "", body, flags=re.S).strip("\n").rstrip()


@pytest.mark.parametrize("title_part", SCREENS)
def test_each_screen_is_copied_from_the_design_without_changes(title_part):
    markup = screen_markup(reference_screen(title_part))
    assert len(markup) > 5000
    assert f'<div data-view="{SCREENS[title_part]}"' in PAGE
    assert markup in PAGE


def test_fonts_colours_and_sizes_come_from_the_design():
    reference_head = re.search(r"<head>(.*?)</head>", reference_screen("Food Delivery Time Estimator"), re.S).group(1)
    assert reference_head in PAGE


def test_only_the_estimator_screen_is_visible_at_first():
    assert '<div data-view="estimator">' in PAGE
    assert '<div data-view="route" hidden>' in PAGE
    assert '<div data-view="timing" hidden>' in PAGE


def test_script_only_uses_fields_that_exist_in_the_design():
    ids = set(re.findall(r"\$\('([^']+)'\)", SCRIPT))
    assert {"eta-range", "eta-clock", "transit-time", "tl-eta-range", "tl-transit"} <= ids
    for element_id in ids:
        assert f'id="{element_id}"' in PAGE, element_id


def test_script_does_not_carry_the_prototype_arithmetic():
    # The prototype guessed the distance from the letters in the address text.
    assert "charCodeAt" not in SCRIPT
    assert "streamlit:setComponentValue" in SCRIPT
