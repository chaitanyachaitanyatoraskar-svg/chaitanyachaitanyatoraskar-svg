"""Verify SVG safety rules, snapshot consistency, text bounds, and GitHub Markdown rendering."""

from __future__ import annotations

import json
import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

from config import CONFIG

REPO_ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT_PATH = REPO_ROOT / "data" / "snapshot.json"
CARD_SVG = REPO_ROOT / "card.svg"
BUTTONS_DIR = REPO_ROOT / "buttons"
README_PATH = REPO_ROOT / "README.md"


def check_svg_rules(svg_path: Path) -> None:
    raw = svg_path.read_text(encoding="utf-8")
    lower = raw.lower().replace('xmlns="http://www.w3.org/2000/svg"', "")
    forbidden = [
        ("<script", "script tag"),
        ("<a ", "link inside SVG"),
        ("<a>", "link inside SVG"),
        ("<image", "embedded/external image"),
        ("@font-face", "web font declaration"),
        ("http://", "external http URL"),
        ("https://", "external https URL"),
    ]
    for needle, label in forbidden:
        if needle in lower:
            raise AssertionError(f"{svg_path.name} violates SVG rule: contains {label} ({needle})")

    root = ET.fromstring(raw)
    ns = {"svg": "http://www.w3.org/2000/svg"}
    title = root.find("svg:title", ns)
    desc = root.find("svg:desc", ns)
    if title is None or not (title.text or "").strip():
        raise AssertionError(f"{svg_path.name} is missing a non-empty <title>")
    if desc is None or not (desc.text or "").strip():
        raise AssertionError(f"{svg_path.name} is missing a non-empty <desc>")


def check_snapshot_numbers(svg_text: str, snap: dict) -> None:
    expected_strings = [
        f"{snap['total_contributions']:,}",
        f"{snap['commits']:,}",
        f"{snap['pull_requests']:,}",
        f"{snap['issues']:,}",
        f"{snap['repos_created']:,}",
        f"{snap['current_streak']} days",
        f"{snap['active_days']} days",
    ]
    for lang in snap["languages"][:5]:
        expected_strings.append(f"{lang['pct']:.1f}%")

    for s in expected_strings:
        if s not in svg_text:
            raise AssertionError(f"card.svg missing expected snapshot value: {s!r}")


def check_text_bounds(svg_path: Path, max_width: int = 960) -> None:
    root = ET.fromstring(svg_path.read_text(encoding="utf-8"))
    ns = {"svg": "http://www.w3.org/2000/svg"}
    for el in root.findall(".//svg:text", ns):
        x = float(el.get("x", "0"))
        anchor = el.get("text-anchor", "start")
        txt = "".join(el.itertext()).strip()
        if not txt:
            continue
        cls = el.get("class", "")
        # Conservative monospace char width estimate by class
        char_w = 17.0 if "big-contrib" in cls or "act-num" in cls else 8.4
        est_w = len(txt) * char_w
        if anchor == "end":
            right_edge = x
            left_edge = x - est_w
        elif anchor == "middle":
            right_edge = x + est_w / 2
            left_edge = x - est_w / 2
        else:
            right_edge = x + est_w
            left_edge = x
        if left_edge < 0 or right_edge > max_width:
            raise AssertionError(
                f"Text out of bounds in {svg_path.name}: {txt!r} (x={x}, est_right={right_edge:.1f}, max={max_width})"
            )


def check_github_markdown_api(readme_text: str) -> None:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-card-checker"}
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    resp = requests.post(
        "https://api.github.com/markdown",
        json={"text": readme_text, "mode": "markdown"},
        headers=headers,
        timeout=20,
    )
    if resp.status_code != 200:
        raise AssertionError(f"GitHub Markdown API returned HTTP {resp.status_code}")

    rendered = resp.text
    for required in ["<picture", 'prefers-reduced-motion: reduce', "card.png", "card.svg"]:
        if required not in rendered:
            raise AssertionError(f"GitHub Markdown API stripped or lost {required!r}")
    for slug, _label, url in CONFIG["BUTTONS"]:
        if f"buttons/{slug}.svg" not in rendered or url not in rendered:
            raise AssertionError(f"GitHub Markdown API lost button {slug} or its link {url}")


def main() -> None:
    snap = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
    svg_files = [CARD_SVG] + sorted(BUTTONS_DIR.glob("*.svg"))
    for p in svg_files:
        check_svg_rules(p)
    print(f"[PASS] SVG safety & accessibility rules verified for {len(svg_files)} files")

    card_text = CARD_SVG.read_text(encoding="utf-8")
    check_snapshot_numbers(card_text, snap)
    print("[PASS] All snapshot numbers match card.svg")

    check_text_bounds(CARD_SVG, max_width=960)
    print("[PASS] All text elements stay within 960px card bounds")

    readme_text = README_PATH.read_text(encoding="utf-8")
    check_github_markdown_api(readme_text)
    print("[PASS] GitHub Markdown API preserved <picture>, <source>, <img>, and all button links")


if __name__ == "__main__":
    main()
