# mekar.

Nicolle Jacquelyn's portfolio: an ASCII lotus digital garden.
Live at **https://nicollej27.github.io**

Everything on the page is generated from this repo, so anyone can clone it and
rebuild the exact same site.

## Rebuild it

```bash
git clone https://github.com/nicollej27/nicollej27.github.io mekar
cd mekar
uv sync --locked      # installs the pinned Python env from uv.lock
uv run python build.py   # or: make
make serve            # preview at http://localhost:8000
```

Needs [uv](https://docs.astral.sh/uv/). Python 3.12 and every package version are
pinned in `.python-version`, `pyproject.toml` and `uv.lock`.

## What the build does

| Input | Output |
|---|---|
| `scripts/lotus.py` (seeded, deterministic) | the ASCII lotus, lily pads and blue ripples |
| `content/decks/*.pdf` | slide images for the click-through decks |
| `content/nicolle.webp` | the cropped About portrait |
| `content/projects/*.jpg`, `content/*.pdf` | project images and the resume |
| `src/index.template.html`, `src/site.js` | page markup, LA clock, slide controls |
| `static/` | `llms.txt`, `.well-known/agents.txt`, `.nojekyll` |

Result: `dist/` (plain HTML, no framework).

## Deploy

Every push to `main` runs `.github/workflows/deploy.yml`, which installs the
locked environment, runs the build on a clean machine and publishes `dist/` to
GitHub Pages. If it builds there, it's reproducible.

## For AI agents

- `/llms.txt`: plain-language map of the site
- `/.well-known/agents.txt`: capability declaration
  ([draft-car-agents-txt](https://datatracker.ietf.org/doc/draft-car-agents-txt-wellknown/))

## Editing

- Text and layout: `src/index.template.html`
- A new deck: drop the PDF in `content/decks/`, add it to `DECKS` in `build.py`,
  and copy one of the existing carousel blocks in the template.

Group projects (StepAhead, News Headline Categorization, Skincare Recommendation,
Spotify, Household Size) were made with teammates; their names are on the slides.
