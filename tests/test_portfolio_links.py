"""The portfolio asks every project page for a milestone line and a notebook index. Guard both."""
from src import build_site as B
from src.data import ROOT


def test_milestones_come_from_the_roadmap_table():
    rows = B.milestones()
    assert [r["num"] for r in rows] == [f"M{i}" for i in range(1, len(rows) + 1)] and len(rows) >= 11
    assert all(r["status"] == "Done" and r["done"] for r in rows)        # done milestones carry their date
    assert B.fmt_date("2026-11-29") == "Nov 29, 2026"


def test_milestone_line_wording():
    rows = [{"num": "M1", "name": "Baseline", "status": "Done", "done": "2026-11-15", "question": ""},
            {"num": "M2", "name": "Missing data", "status": "In progress", "done": "", "question": ""},
            {"num": "M3", "name": "Curves", "status": "Planned", "done": "", "question": ""}]
    assert B.milestone_line(rows) == "Milestone 2 of 3 \u00b7 Missing data"
    rows[1].update(status="Done", done="2026-12-01")
    rows[2].update(status="Done", done="2026-12-02")
    assert B.milestone_line(rows) == "All 3 milestones done \u00b7 last: M3 Curves (Dec 2, 2026)"


def test_notebook_index_lists_every_notebook_with_absolute_links():
    stems = sorted(p.stem for p in (ROOT / "notebooks").glob("*.ipynb"))
    page = B.notebook_index([(s, s.replace("_", " ")) for s in stems])
    for stem in stems:
        assert f'href="/scott/{B.SLUG}/notebooks/{stem}.html"' in page
        assert stem in B.NOTEBOOK_BLURBS and B.NOTEBOOK_BLURBS[stem]       # a one-line description for each
    for needle in ("sx-backbar", "/scott/backbar.css", 'content="noindex, nofollow"'):
        assert needle in page
    assert 'href="notebooks/' not in page                                  # no relative links on a sub-page


def test_template_has_the_hooks_the_portfolio_relies_on():
    page = (ROOT / "site_template" / "index.html").read_text(encoding="utf-8")
    assert 'id="notebooks"' in page and 'id="roadmap"' in page             # the card falls back to #notebooks
    assert "{{milestone_line}}" in page and f"/scott/{{{{slug}}}}/notebooks/" in page
