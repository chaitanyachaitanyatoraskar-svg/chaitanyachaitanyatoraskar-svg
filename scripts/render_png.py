"""Render a still PNG of card.svg using headless Chrome with reduced motion enabled."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
CARD_SVG = REPO_ROOT / "card.svg"
CARD_PNG = REPO_ROOT / "card.png"


def find_chrome() -> str:
    candidates = [
        os.environ.get("CHROME_BIN", ""),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
        shutil.which("chromium-browser") or "",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return c
    raise RuntimeError("Headless Chrome/Chromium binary not found; set CHROME_BIN")


def render_svg_to_png(chrome: str, svg_path: Path, png_path: Path) -> None:
    svg_text = svg_path.read_text(encoding="utf-8")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        html_path = tmp / "render.html"
        raw_png = tmp / "raw.png"
        html_path.write_text(
            f"""<!doctype html>
<html>
<head><meta charset="utf-8"><style>
  html, body {{ margin: 0; padding: 0; background: #0d1117; overflow: hidden; }}
  svg {{ display: block; width: 960px; height: 1368px; }}
</style></head>
<body>{svg_text}</body>
</html>""",
            encoding="utf-8",
        )
        cmd = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--force-prefers-reduced-motion",
            "--window-size=960,1368",
            "--force-device-scale-factor=1",
            f"--screenshot={raw_png}",
            html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0 or not raw_png.exists():
            raise RuntimeError(f"Headless Chrome screenshot failed: {res.stderr}")

        img = Image.open(raw_png)
        if img.size != (960, 1368):
            img = img.crop((0, 0, 960, 1368))
        img.save(png_path, format="PNG", optimize=True)
        print(f"Wrote {png_path} ({img.size[0]}x{img.size[1]})")


def main() -> None:
    chrome = find_chrome()
    render_svg_to_png(chrome, CARD_SVG, CARD_PNG)
    for variant in ("rounded", "circle"):
        svg_p = REPO_ROOT / f"card-{variant}.svg"
        png_p = REPO_ROOT / f"card-{variant}.png"
        if svg_p.exists():
            render_svg_to_png(chrome, svg_p, png_p)


if __name__ == "__main__":
    main()
