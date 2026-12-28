"""The presentation: its numbers match FINDINGS.md, and the finished files in deck/dist/ are complete and up to date."""

import zipfile

from PIL import Image

from deck import slides
from deck.checks import problems
from deck.numbers import ROOT

DIST = ROOT / "deck" / "dist"
BASE = "diabetes-prediction-deck"


def test_every_number_on_a_slide_matches_findings():
    assert problems() == []


def test_findings_quotes_the_figures_the_slides_show():
    text = (ROOT / "docs" / "FINDINGS.md").read_text(encoding="utf-8")
    for needle in [
        "×25.6",
        "×6.2",
        "×5.5",
        "0.33",
        "0.17",
        "0.09",
        "19 points",
        "3.9%",
        "961",
        "21 more",
        "33.3% too uncertain",
    ]:
        assert needle in text, needle


def test_slides_follow_the_plans_rules():
    assert len(slides.SLIDES) == 12 and len(slides.APPENDIX) == 5
    for s in slides.ALL:
        assert s["headline"].strip() and s["notes"].strip()
        assert len(s["headline"]) <= 90, s["id"]
        assert len(s.get("body", "").split()) <= 30, s["id"]  # about 25 words, the notes carry the rest
        assert "{" not in s["headline"] + s.get("body", "") + s["notes"], s["id"]  # no unfilled placeholder
    assert slides.SLIDES[10]["headline"].startswith("On women outside the data")  # the outside-data result is slide 11


def test_all_four_formats_exist_and_are_up_to_date():
    for name in [f"{BASE}.html", f"{BASE}.pdf", f"{BASE}.pptx", f"{BASE}-slides.zip", "cover.png"]:
        assert (DIST / name).stat().st_size > 10_000, name
    page = (DIST / f"{BASE}.html").read_text(encoding="utf-8")
    assert 'name="robots" content="noindex' in page and "/scott/backbar.css" in page
    for s in slides.ALL:  # a stale deck would miss a changed headline
        assert s["headline"].replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;") in page.replace(
            "&#x27;", "'"
        ), s["id"]
    pngs = sorted((DIST / "png").glob("*.png"))
    assert len(pngs) == 17
    assert Image.open(pngs[0]).size == (1920, 1080)
    with zipfile.ZipFile(DIST / f"{BASE}-slides.zip") as z:
        assert len(z.namelist()) == 17


def test_pdf_and_powerpoint_have_every_slide_with_notes():
    from pptx import Presentation
    from pypdf import PdfReader

    assert len(PdfReader(str(DIST / f"{BASE}.pdf")).pages) == 17
    prs = Presentation(str(DIST / f"{BASE}.pptx"))
    assert len(prs.slides) == 17
    for sl, s in zip(prs.slides, slides.ALL):
        assert sl.notes_slide.notes_text_frame.text == s["notes"]
        assert any(s["headline"] in sh.text_frame.text for sh in sl.shapes if sh.has_text_frame)


def test_site_build_publishes_the_deck():
    text = (ROOT / "site_template" / "index.html").read_text(encoding="utf-8")
    for f in [f"{BASE}.html", f"{BASE}.pdf", f"{BASE}.pptx", f"{BASE}-slides.zip"]:
        assert f"deck/{f}" in text and (DIST / f).exists(), f
