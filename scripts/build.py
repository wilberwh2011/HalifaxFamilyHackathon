"""
Builds the self-contained index.html (repo root) from src/template.html.

All images and the music are embedded as base64 data URIs, so index.html
works on its own: GitHub Pages, opened from disk, or emailed.

Requires: pip install numpy pillow
Usage (from the repo root):  python scripts/build.py

Placeholders replaced in the template:
  __CFG__       rocket flight path, rocket box, zoom-circle positions, poster aspect
  __LOGO__      4 Links Venture logo
  __CURIO__     CurioSeed logo        __CURIO_AR__  its width/height ratio
  __MENTORS__   Mentors poster (rocket removed)
  __JUDGES__    Judges poster (rocket removed)
  __ROCKET__    rocket cut-out
  __MUSIC__     background music
"""
import base64
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
GEN = ASSETS / "generated"

MUSIC = ASSETS / "space.mp3"   # change this to swap the soundtrack

# Zoom circles on the posters (original pixels): centre x, centre y list, radius
CIRCLE_X, CIRCLE_YS, CIRCLE_R = 412, (1222, 1943, 2663), 285


def data_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def flight_path(meta: dict) -> list:
    """Smooth the detected dots into ~27 points, start off-screen left,
    end at the rocket's resting centre. Returned as fractions of poster W/H."""
    W, H = meta["size"]
    pts = np.array(meta["dots"])
    bins = np.linspace(pts[:, 0].min() - 1, pts[:, 0].max() + 1, 28)
    smooth = [pts[(pts[:, 0] >= a) & (pts[:, 0] < b)].mean(0)
              for a, b in zip(bins[:-1], bins[1:])
              if ((pts[:, 0] >= a) & (pts[:, 0] < b)).any()]
    rb = meta["rocket"]
    end = ((rb["x"] + rb["w"] / 2) * W, (rb["y"] + rb["h"] / 2) * H)
    start = (-0.12 * W, smooth[0][1] + 20)
    path = [start, *map(tuple, smooth), end]
    return [[round(float(x) / W, 5), round(float(y) / H, 5)] for x, y in path]


def main() -> None:
    meta = json.loads((GEN / "meta.json").read_text())["Mentors"]
    W, H = meta["size"]
    cfg = {
        "path": flight_path(meta),
        "rocket": meta["rocket"],
        "circles": [[CIRCLE_X / W, cy / H, CIRCLE_R / W] for cy in CIRCLE_YS],
        "aspect": W / H,
    }
    cw, ch = Image.open(ASSETS / "CurioSeed_logo.png").size

    html = (ROOT / "src" / "template.html").read_text(encoding="utf-8")
    replacements = {
        "__CFG__": json.dumps(cfg),
        "__LOGO__": data_uri(ASSETS / "4_links_venture_logo.jpeg", "image/jpeg"),
        "__MENTORS__": data_uri(GEN / "Mentors_bg.jpg", "image/jpeg"),
        "__JUDGES__": data_uri(GEN / "Judges_bg.jpg", "image/jpeg"),
        "__CURIO_AR__": str(round(cw / ch, 4)),
        "__CURIO__": data_uri(ASSETS / "CurioSeed_logo.png", "image/png"),
        "__MUSIC__": data_uri(MUSIC, "audio/mpeg"),
        "__ROCKET__": data_uri(GEN / "rocket.png", "image/png"),
    }
    for key, value in replacements.items():
        html = html.replace(key, value)

    out = ROOT / "index.html"
    out.write_text(html, encoding="utf-8", newline="\n")
    print(f"Built {out.name} ({out.stat().st_size / 1024 / 1024:.1f} MB)")


if __name__ == "__main__":
    main()
