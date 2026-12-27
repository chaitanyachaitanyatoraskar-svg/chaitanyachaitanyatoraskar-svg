"""Convert an external portrait photo into a crisp 56x56 4-shade pixel grid JSON."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageOps

from config import CONFIG

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = REPO_ROOT / "data" / "portrait_grid.json"


def generate_portrait_grid(src_path: Path, size: int = 56) -> dict:
    """Isolate Spider-Man + bouquet from room background and quantize with crisp outlines."""
    if not src_path.exists():
        raise FileNotFoundError(f"Portrait source not found outside repo: {src_path}")

    img = Image.open(src_path).convert("RGB")
    img_sharp = ImageEnhance.Sharpness(img).enhance(1.6)
    img_contrast = ImageEnhance.Contrast(img_sharp).enhance(1.25)
    img_small = ImageOps.fit(img_contrast, (size, size), method=Image.Resampling.LANCZOS)

    rgb = np.asarray(img_small, dtype=np.float32) / 255.0
    r_ch, g_ch, b_ch = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    max_c = np.maximum(np.maximum(r_ch, g_ch), b_ch)
    min_c = np.minimum(np.minimum(r_ch, g_ch), b_ch)
    sat = np.where(max_c > 0, (max_c - min_c) / (max_c + 1e-6), 0.0)
    lum = 0.30 * r_ch + 0.52 * g_ch + 0.18 * b_ch

    # Foreground subject mask (Spider-Man + bouquet)
    is_red = (r_ch - np.maximum(g_ch, b_ch)) > 0.10
    is_blue = (b_ch - r_ch) > 0.07
    is_bright = lum > 0.46
    yy, xx = np.ogrid[:size, :size]
    in_bouquet_zone = (xx >= int(size * 0.48)) & (yy >= int(size * 0.10)) & (yy <= int(size * 0.86)) & (lum > 0.22) & (sat > 0.14)

    fg_mask = is_red | is_blue | is_bright | in_bouquet_zone

    # Dilate slightly by 1px inside subject to keep black eye-borders/webbing attached,
    # while pruning isolated specks in the upper-left background.
    cleaned = fg_mask.copy()
    for row in range(size):
        for col in range(size):
            r0, r1 = max(0, row - 1), min(size, row + 2)
            c0, c1 = max(0, col - 1), min(size, col + 2)
            neighbors = int(np.sum(fg_mask[r0:r1, c0:c1])) - (1 if fg_mask[row, col] else 0)
            if fg_mask[row, col] and neighbors < 2:
                cleaned[row, col] = False
            elif not fg_mask[row, col] and neighbors >= 6 and lum[row, col] < 0.25:
                # Keep dark interior outlines (eye rims, web lines) as level 1 instead of holes
                cleaned[row, col] = True

    grid: list[list[int]] = []
    for row in range(size):
        out_row: list[int] = []
        for col in range(size):
            if not cleaned[row, col]:
                out_row.append(0)
                continue
            v = float(lum[row, col])
            if v < 0.22:
                lvl = 1  # Dark outlines / eye borders / shadows
            elif v < 0.38:
                lvl = 2  # Red/blue suit midtones & stems
            elif v < 0.62:
                lvl = 3  # Lit suit & bouquet wrap
            else:
                lvl = 4  # White Spider-Man eyes & bright daisy petals
            out_row.append(lvl)
        grid.append(out_row)

    return {"size": size, "grid": grid}


def main() -> None:
    src = Path(CONFIG["PORTRAIT_SOURCE"])
    payload = generate_portrait_grid(src, size=56)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {payload['size']}x{payload['size']} crisp portrait grid to {OUT_PATH}")


if __name__ == "__main__":
    main()
