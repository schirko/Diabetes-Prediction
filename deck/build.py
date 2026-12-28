"""Build the presentation: HTML, PNG slide images, PDF and PowerPoint, all from deck.slides.

    python -m deck.build

Needs (once): pip install -r requirements.txt  and  python -m playwright install chromium
Writes deck/dist/. Commit that folder; `python -m src.build_site` copies it into the site.
"""

import base64
import html
import shutil
import zipfile
from pathlib import Path

from . import visuals
from .checks import check
from .numbers import ROOT
from .slides import ALL, SLIDES

DIST = ROOT / "deck" / "dist"
BASE = "diabetes-prediction-deck"
TITLE = "Diabetes Prediction & Classification"
AUTHOR = "Scott Schirkofsky"
WIDTH, HEIGHT = 1920, 1080

CSS = """
:root { --bg:#FBFAF6; --ink:#1C211E; --muted:#5F6762; --line:#E6E4DC; --green:#23855A; --warm:#B26B16; }
* { box-sizing:border-box; }
.slide { position:relative; width:1920px; height:1080px; background:var(--bg); color:var(--ink); overflow:hidden;
         font-family:Inter,"Segoe UI",system-ui,Arial,sans-serif; }
.slide .kicker { position:absolute; left:110px; top:52px; font-size:22px; letter-spacing:.14em; text-transform:uppercase; color:var(--green); font-weight:600; }
.slide h1 { position:absolute; left:110px; top:96px; width:1700px; margin:0; font-size:62px; line-height:1.13; font-weight:700; letter-spacing:-.01em; }
.slide .vis { position:absolute; left:90px; top:318px; width:1100px; height:640px; display:flex; align-items:center; justify-content:center; }
.slide .vis img { width:1100px; height:auto; max-height:640px; object-fit:contain; }
.slide .side { position:absolute; left:1260px; top:330px; width:550px; }
.slide .side p { margin:0; font-size:35px; line-height:1.42; color:var(--ink); }
.slide .chip { display:inline-block; margin-top:34px; padding:9px 20px; border:2px solid var(--line); border-radius:999px; font-size:24px; color:var(--muted); background:#fff; }
.slide .chip b { color:var(--green); }
.slide .foot { position:absolute; left:110px; right:110px; bottom:36px; display:flex; justify-content:space-between; font-size:22px; color:var(--muted); }
.slide .cols { position:absolute; left:110px; top:320px; width:1700px; display:flex; gap:44px; }
.slide .col { flex:1; background:#fff; border:2px solid var(--line); border-radius:20px; padding:34px 38px; min-height:600px; }
.slide .col h2 { margin:0 0 22px; font-size:38px; color:var(--green); }
.slide .col:nth-child(2) h2 { color:var(--warm); } .slide .col:nth-child(3) h2 { color:var(--ink); }
.slide .col li { font-size:31px; line-height:1.4; margin-bottom:22px; list-style:none; position:relative; padding-left:0; }
.slide .col ul { margin:0; padding:0; }
.slide .bul { position:absolute; left:110px; top:330px; width:1650px; }
.slide .bul li { font-size:38px; line-height:1.42; margin-bottom:26px; margin-left:34px; }
.slide .gloss { position:absolute; left:110px; top:320px; width:1700px; display:grid; grid-template-columns:1fr 1fr; gap:22px 44px; }
.slide .gloss div { background:#fff; border:2px solid var(--line); border-radius:16px; padding:20px 28px; font-size:27px; line-height:1.38; color:var(--muted); }
.slide .gloss b { display:block; color:var(--green); font-size:31px; margin-bottom:4px; }
"""


def _b64(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()


def _label(i, total, slide):
    if slide["id"].startswith("a"):
        return f"Appendix {slide['id'][1:]} of {sum(1 for s in ALL if s['id'].startswith('a'))}"
    return f"{i + 1} of {len(SLIDES)}"


def slide_html(i, slide, imgs) -> str:
    e = html.escape
    parts = [
        f'<section class="slide" id="{slide["id"]}">',
        f'<div class="kicker">{e(TITLE)}</div>',
        f"<h1>{e(slide['headline'])}</h1>",
    ]
    if slide.get("visual"):
        parts.append(f'<div class="vis"><img src="{_b64(imgs[slide["visual"]])}" alt=""></div>')
        chip = f'<div class="chip">How solid: <b>{e(slide["solid"])}</b></div>' if slide.get("solid") else ""
        parts.append(f'<div class="side"><p>{e(slide["body"])}</p>{chip}</div>')
    elif slide.get("columns"):
        cols = "".join(
            f"<div class='col'><h2>{e(h)}</h2><ul>" + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul></div>"
            for h, items in slide["columns"]
        )
        parts.append(f'<div class="cols">{cols}</div>')
    elif slide.get("bullets"):
        parts.append('<ul class="bul">' + "".join(f"<li>{e(b)}</li>" for b in slide["bullets"]) + "</ul>")
    elif slide.get("glossary"):
        parts.append(
            '<div class="gloss">' + "".join(f"<div><b>{e(t)}</b>{e(d)}</div>" for t, d in slide["glossary"]) + "</div>"
        )
    parts.append(
        f'<div class="foot"><span>{e(AUTHOR)} · {e(TITLE)}</span><span>{e(_label(i, len(ALL), slide))}</span></div></section>'
    )
    return "".join(parts)


def single_page(i, slide, imgs) -> str:
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS} body{{margin:0}}</style></head><body>{slide_html(i, slide, imgs)}</body></html>'


def deck_page(imgs) -> str:
    from src.build_site import backbar

    slides = "".join(
        f'<div class="frame" data-n="{i}" hidden>{slide_html(i, s, imgs)}</div>' for i, s in enumerate(ALL)
    )
    notes = "".join(f'<div class="note" data-n="{i}" hidden>{html.escape(s["notes"])}</div>' for i, s in enumerate(ALL))
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{html.escape(TITLE)}: the presentation</title>
<link rel="stylesheet" href="/scott/backbar.css">
<link rel="icon" href="/scott/favicon.ico" sizes="32x32">
<link rel="icon" type="image/png" sizes="16x16" href="/scott/favicon-16.png">
<link rel="icon" type="image/png" sizes="32x32" href="/scott/favicon-32.png">
<link rel="apple-touch-icon" href="/scott/apple-touch-icon.png">
<style>{CSS}
html,body {{ margin:0; height:100%; background:#E9E7DF; font-family:Inter,"Segoe UI",system-ui,Arial,sans-serif; }}
#app {{ display:flex; flex-direction:column; height:100vh; }}
#stage {{ flex:1; position:relative; overflow:hidden; }}
.frame {{ position:absolute; left:50%; top:50%; transform-origin:0 0; box-shadow:0 8px 40px rgba(0,0,0,.15); }}
#bar {{ display:flex; gap:14px; align-items:center; justify-content:center; padding:10px; background:#fff; border-top:1px solid #E6E4DC; font-size:15px; color:#5F6762; }}
#bar button {{ font:inherit; padding:8px 18px; border:1px solid #D5D3CB; border-radius:999px; background:#fff; cursor:pointer; color:#1C211E; }}
#bar a {{ color:#23855A; text-decoration:none; font-weight:600; }}
#notes {{ position:fixed; left:0; right:0; bottom:0; max-height:34vh; overflow:auto; background:#1C211E; color:#F3F1EA; padding:18px 28px 22px; font-size:19px; line-height:1.55; display:none; }}
#notes.on {{ display:block; }}
</style></head>
<body><div id="app">{backbar()}
<div id="stage">{slides}</div>
<div id="bar"><button id="prev">← Back</button><span id="count"></span><button id="next">Next →</button><button id="tn">Speaker notes (N)</button>
<a href="{BASE}.pdf" download>PDF</a><a href="{BASE}.pptx" download>PowerPoint</a><a href="{BASE}-slides.zip" download>Slide images</a></div></div>
<div id="notes">{notes}</div>
<script>
var frames=[].slice.call(document.querySelectorAll('.frame')),notes=[].slice.call(document.querySelectorAll('.note')),n=0,stage=document.getElementById('stage');
function fit(){{var s=Math.min(stage.clientWidth/{WIDTH},stage.clientHeight/{HEIGHT})*0.98;frames.forEach(function(f){{f.style.transform='scale('+s+') translate(-50%,-50%)';}});}}
function show(k){{n=Math.max(0,Math.min(frames.length-1,k));frames.forEach(function(f,i){{f.hidden=i!==n;}});notes.forEach(function(f,i){{f.hidden=i!==n;}});
 document.getElementById('count').textContent=(n<{len(SLIDES)}?'Slide '+(n+1)+' of {len(SLIDES)}':'Appendix '+(n-{len(SLIDES)}+1)+' of {len(ALL) - len(SLIDES)}');history.replaceState(null,'','#'+(n+1));}}
document.getElementById('prev').onclick=function(){{show(n-1)}};document.getElementById('next').onclick=function(){{show(n+1)}};
document.getElementById('tn').onclick=function(){{document.getElementById('notes').classList.toggle('on')}};
document.addEventListener('keydown',function(e){{if(e.key==='ArrowRight'||e.key===' '||e.key==='PageDown')show(n+1);else if(e.key==='ArrowLeft'||e.key==='PageUp')show(n-1);else if(e.key==='n'||e.key==='N')document.getElementById('notes').classList.toggle('on');}});
var tx=null;document.addEventListener('touchstart',function(e){{tx=e.touches[0].clientX}});document.addEventListener('touchend',function(e){{if(tx===null)return;var d=e.changedTouches[0].clientX-tx;if(Math.abs(d)>50)show(n+(d<0?1:-1));tx=null;}});
window.addEventListener('resize',fit);fit();show(parseInt((location.hash||'#1').slice(1),10)-1||0);
</script></body></html>"""


def render_png(imgs, out: Path):
    from playwright.sync_api import sync_playwright

    out.mkdir(parents=True, exist_ok=True)
    names = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
        for i, s in enumerate(ALL):
            page.set_content(single_page(i, s, imgs), wait_until="load")
            page.evaluate("document.fonts.ready")
            name = f"slide-{i + 1:02d}.png" if i < len(SLIDES) else f"appendix-{i - len(SLIDES) + 1}.png"
            page.screenshot(path=str(out / name))
            names.append(name)
        browser.close()
    return names


def make_pdf(png_dir: Path, names, path: Path):
    import img2pdf

    path.write_bytes(
        img2pdf.convert(
            [str(png_dir / n) for n in names],
            layout_fun=img2pdf.get_layout_fun((img2pdf.px_to_pt(WIDTH, 96), img2pdf.px_to_pt(HEIGHT, 96))),
        )
    )


def make_pptx(imgs, path: Path):
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Emu, Pt

    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)  # 13.333 x 7.5 in
    k = 12192000 / WIDTH  # EMU per slide pixel
    px = lambda v: Emu(int(v * k))
    pt = lambda v: Pt(v * 0.5625 * 1.0)  # slide px -> points (1920 px = 960 pt wide)
    INK, MUTED, GREEN, WARM = (
        RGBColor(0x1C, 0x21, 0x1E),
        RGBColor(0x5F, 0x67, 0x62),
        RGBColor(0x23, 0x85, 0x5A),
        RGBColor(0xB2, 0x6B, 0x16),
    )
    font = "Segoe UI"

    def text(sl, x, y, w, h, paragraphs, size, color=INK, bold=False, space=0):
        tb = sl.shapes.add_textbox(px(x), px(y), px(w), px(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        for j, para in enumerate(paragraphs):
            p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
            r = p.add_run()
            r.text = para
            r.font.size = pt(size)
            r.font.bold = bold
            r.font.color.rgb = color
            r.font.name = font
            if space:
                p.space_after = pt(space)
        return tb

    for i, s in enumerate(ALL):
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        sl.background.fill.solid()
        sl.background.fill.fore_color.rgb = RGBColor(0xFB, 0xFA, 0xF6)
        text(sl, 110, 52, 900, 30, [TITLE.upper()], 22, GREEN, True)
        text(sl, 110, 96, 1700, 160, [s["headline"]], 62, INK, True)
        if s.get("visual"):
            from PIL import Image

            iw, ih = Image.open(imgs[s["visual"]]).size
            h = min(640, 1100 * ih / iw)
            w = h * iw / ih
            sl.shapes.add_picture(
                str(imgs[s["visual"]]), px(90 + (1100 - w) / 2), px(318 + (640 - h) / 2), px(w), px(h)
            )
            text(sl, 1260, 330, 550, 520, [s["body"]], 35, INK)
            if s.get("solid"):
                text(sl, 1260, 790, 550, 50, [f"How solid: {s['solid']}"], 24, MUTED)
        elif s.get("columns"):
            for c, (head, items) in enumerate(s["columns"]):
                x = 110 + c * (544 + 44)
                text(sl, x, 330, 544, 60, [head], 38, [GREEN, WARM, INK][c], True)
                text(sl, x, 410, 544, 540, items, 31, INK, space=18)
        elif s.get("bullets"):
            text(sl, 110, 330, 1650, 640, ["•  " + b for b in s["bullets"]], 38, INK, space=18)
        elif s.get("glossary"):
            for j, (term, d) in enumerate(s["glossary"]):
                x = 110 + (j % 2) * 872
                y = 320 + (j // 2) * 220
                text(sl, x, y, 828, 40, [term], 31, GREEN, True)
                text(sl, x, y + 46, 828, 160, [d], 27, MUTED)
        text(sl, 110, 1020, 1000, 30, [f"{AUTHOR} · {TITLE}"], 22, MUTED)
        lab = _label(i, len(ALL), s)
        tb = text(sl, 1310, 1020, 500, 30, [lab], 22, MUTED)
        tb.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
        sl.notes_slide.notes_text_frame.text = s["notes"]
    prs.save(path)


def main():
    check()
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    tmp = DIST.parent / "_visuals"
    imgs = visuals.render_all(tmp)
    names = render_png(imgs, DIST / "png")
    make_pdf(DIST / "png", names, DIST / f"{BASE}.pdf")
    make_pptx(imgs, DIST / f"{BASE}.pptx")
    (DIST / f"{BASE}.html").write_text(deck_page(imgs), encoding="utf-8")
    with zipfile.ZipFile(DIST / f"{BASE}-slides.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            z.write(DIST / "png" / n, n)
    shutil.copy(DIST / "png" / names[0], DIST / "cover.png")
    shutil.rmtree(tmp)
    print(f"Deck written to {DIST} ({len(SLIDES)} slides + {len(ALL) - len(SLIDES)} appendix)")


if __name__ == "__main__":
    main()
