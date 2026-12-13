"""Build the mekar. portfolio site into dist/.

Everything on the page is generated from files in this repo:
  scripts/lotus.py           -> the ASCII lotus scene (deterministic, seeded)
  content/decks/*.pdf        -> slide images for the click-through decks
  content/nicolle.webp       -> cropped portrait for the About section
  content/projects/*.jpg     -> project images
  src/index.template.html    -> page markup
  static/                    -> llms.txt, .well-known/agents.txt, .nojekyll

Run with:  uv run python build.py      (or: make)
"""
import html
import json
import shutil
import subprocess
import sys
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
BUILD = ROOT / "build"

# colours of the lotus layers, in the order scripts/lotus.py writes them
LAYER_COLORS = ["#B23A6E", "#E29AB9", "#C98A1E", "#9FB6DB", "#86A066", "#A9849A"]
DECKS = {"step": "stepahead.pdf", "news": "news-headlines.pdf", "skin": "skincare.pdf"}
SLIDE_WIDTH = 960
# portrait crop chosen on the design canvas (fractions trimmed from each side)
PHOTO_CROP = {"top": 0.090631, "right": 0.262648, "bottom": 0.050148, "left": 0.295171}
PHOTO_FOCUS = (0.529151, 0.643785)  # object-position used on the canvas
PHOTO_BOX = (440, 570)              # 2x the 220 x 285 frame


def lotus_layers() -> str:
    out = BUILD / "lotus.json"
    subprocess.run([sys.executable, str(ROOT / "scripts" / "lotus.py"), str(out)], check=True)
    data = json.loads(out.read_text())
    pres = []
    for i, layer in enumerate(data["layers"]):
        if not layer["text"].strip():
            continue
        pres.append(
            f'<pre aria-hidden="true" style="position: absolute; left: 0; top: {layer["top"]}em; '
            f'margin: 0; font: inherit; line-height: 1; white-space: pre; color: {LAYER_COLORS[i]}">'
            f'{html.escape(layer["text"])}</pre>'
        )
    return "\n".join(pres) + "\n"


def render_decks() -> dict:
    decks = {}
    for key, pdf in DECKS.items():
        doc = fitz.open(ROOT / "content" / "decks" / pdf)
        paths = []
        for n, page in enumerate(doc, start=1):
            zoom = SLIDE_WIDTH / page.rect.width
            pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            rel = f"assets/slides/{key}-{n:02d}.jpg"
            img.save(DIST / rel, quality=80, optimize=False)
            paths.append(rel)
        decks[key] = paths
        print(f"  {key}: {len(paths)} slides")
    return decks


def portrait():
    im = Image.open(ROOT / "content" / "nicolle.webp").convert("RGB")
    W, H = im.size
    c = PHOTO_CROP
    im = im.crop((int(W * c["left"]), int(H * c["top"]), int(W * (1 - c["right"])), int(H * (1 - c["bottom"]))))
    bw, bh = PHOTO_BOX
    w, h = im.size
    tw, th = w, int(w * bh / bw)
    if th > h:
        th, tw = h, int(h * bw / bh)
    x, y = int((w - tw) * PHOTO_FOCUS[0]), int((h - th) * PHOTO_FOCUS[1])
    im.crop((x, y, x + tw, y + th)).resize(PHOTO_BOX, Image.LANCZOS).save(DIST / "assets/img/nicolle.jpg", quality=85)


def main():
    shutil.rmtree(DIST, ignore_errors=True)
    BUILD.mkdir(exist_ok=True)
    for d in ("assets/img", "assets/slides"):
        (DIST / d).mkdir(parents=True, exist_ok=True)

    print("drawing the lotus…")
    layers = lotus_layers()
    print("rendering slide decks…")
    decks = render_decks()
    print("cropping portrait and copying assets…")
    portrait()
    for f in (ROOT / "content" / "projects").glob("*.jpg"):
        shutil.copy(f, DIST / "assets/img" / f.name)
    shutil.copy(ROOT / "content" / "NicolleJacquelyn_resume.pdf", DIST / "assets")
    shutil.copytree(ROOT / "static", DIST, dirs_exist_ok=True)
    shutil.copy(ROOT / "src" / "site.js", DIST / "site.js")

    page = (ROOT / "src" / "index.template.html").read_text()
    page = page.replace("<!-- LOTUS:LAYERS -->\n", layers)
    for key, slides in decks.items():
        page = page.replace("{{%s_FIRST}}" % key.upper(), slides[0])
        page = page.replace("{{%s_LABEL}}" % key.upper(), f"1 / {len(slides)}")
    page = page.replace("{{DECKS_JSON}}", json.dumps(decks))
    assert "{{" not in page, "unfilled placeholder in template"
    (DIST / "index.html").write_text(page)
    print(f"done -> {DIST}/index.html")


if __name__ == "__main__":
    main()
