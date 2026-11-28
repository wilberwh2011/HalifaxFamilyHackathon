"""
One-time asset preparation for the Halifax Family Hackathon intro page.

For each poster (Mentors.png, Judges.png) this script:
  1. Cuts the red rocket out into a transparent PNG (assets/generated/rocket.png)
  2. Removes the rocket from the poster and patches the gap with matching
     background grid (assets/generated/<Name>_bg.jpg)
  3. Detects the yellow dotted trajectory and the rocket's bounding box and
     saves them to assets/generated/meta.json (used by build.py for the flight path)

You only need to re-run this if the poster images change.
Requires: pip install pillow numpy scipy

Usage (from the repo root):  python scripts/prep_assets.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
GEN = ASSETS / "generated"
GEN.mkdir(parents=True, exist_ok=True)

BG = np.array([15, 58, 120])        # poster background navy
ROCKET_BOX = (580, 800, 1930, 2210)  # y0, y1, x0, x1 search window (original pixels)
GRID = 72                            # background grid spacing in pixels
MAJOR_ROWS = (720, 721)              # brighter grid line that crosses the rocket


def process(name: str) -> dict:
    im = np.array(Image.open(ASSETS / f"{name}.png").convert("RGB")).astype(int)
    y0, y1, x0, x1 = ROCKET_BOX
    box = im[y0:y1, x0:x1]
    diff = np.abs(box - BG).sum(2)

    # --- isolate the rocket: largest strongly-coloured blob in the window
    mask = diff > 160
    lab, n = nd.label(nd.binary_dilation(mask, iterations=2))
    sizes = nd.sum(mask, lab, range(1, n + 1))
    rocket = lab == (np.argmax(sizes) + 1)
    ys, xs = np.nonzero(rocket)
    ry0, ry1, rx0, rx1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1

    # --- rocket PNG with soft alpha
    alpha = np.clip((diff[ry0:ry1, rx0:rx1] - 20) * 3, 0, 255) * rocket[ry0:ry1, rx0:rx1]
    rgba = np.dstack([box[ry0:ry1, rx0:rx1], alpha]).astype(np.uint8)
    if name == "Mentors":  # same rocket on both posters; save once
        Image.fromarray(rgba, "RGBA").save(GEN / "rocket.png")

    # --- patch the poster: copy grid from 3 cells further down
    patch = nd.binary_dilation(rocket, iterations=4)
    shift = 3 * GRID
    source = im[y0 + shift:y1 + shift, x0:x1]
    fixed = box.copy()
    fixed[patch] = source[patch]
    for r in MAJOR_ROWS:  # restore the brighter major grid line
        rr = r - y0
        fixed[rr][patch[rr]] = np.maximum(fixed[rr][patch[rr]], im[r, 2300])
    im[y0:y1, x0:x1] = fixed
    Image.fromarray(im.astype(np.uint8)).save(GEN / f"{name}_bg.jpg", quality=88)

    # --- yellow dotted trajectory (centroids of each dot)
    yellow = (im[:, :, 0] > 180) & (im[:, :, 1] > 150) & (im[:, :, 2] < 130)
    sub = yellow[650:850, 150:1990]
    lab2, n2 = nd.label(sub)
    centres = nd.center_of_mass(sub, lab2, range(1, n2 + 1))
    dots = sorted((float(c[1] + 150), float(c[0] + 650)) for c in centres)

    H, W = im.shape[:2]
    return {
        "size": [W, H],
        "rocket": {"x": (rx0 + x0) / W, "y": (ry0 + y0) / H,
                   "w": (rx1 - rx0) / W, "h": (ry1 - ry0) / H},
        "dots": dots,
    }


if __name__ == "__main__":
    meta = {name: process(name) for name in ("Mentors", "Judges")}
    (GEN / "meta.json").write_text(json.dumps(meta))
    print("Wrote", ", ".join(p.name for p in sorted(GEN.iterdir())))
