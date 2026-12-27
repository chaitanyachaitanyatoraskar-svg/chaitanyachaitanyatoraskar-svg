"""Render the animated 960px profile card.svg and button SVGs from snapshot.json."""

from __future__ import annotations

import html
import json
from datetime import datetime
from pathlib import Path

from config import CONFIG

REPO_ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT_PATH = REPO_ROOT / "data" / "snapshot.json"
PORTRAIT_PATH = REPO_ROOT / "data" / "portrait_grid.json"
STACK_ICONS_PATH = REPO_ROOT / "data" / "stack_icons.json"
CARD_SVG_PATH = REPO_ROOT / "card.svg"
BUTTONS_DIR = REPO_ROOT / "buttons"

WIDTH = 960
HEIGHT = 1368
BG = CONFIG["BG"]
BORDER = "#21262d"
TEXT = "#f0f6fc"
MUTED = "#8b949e"
DIM = "#161b22"
SHADES = CONFIG["SHADES"]  # darkest -> brightest

# 5x7 pixel font for uppercase letters
PIXEL_FONT: dict[str, list[str]] = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}

# Brand colors & short glyph badges for Languages & Stack
STACK_BRANDS: dict[str, tuple[str, str, str]] = {
    "TypeScript": ("#3178c6", "#ffffff", "TS"),
    "JavaScript": ("#f7df1e", "#111111", "JS"),
    "Python": ("#3776ab", "#ffd43b", "PY"),
    "Java": ("#e76f00", "#ffffff", "JV"),
    "React": ("#20232a", "#61dafb", "⚛"),
    "Next.js": ("#000000", "#ffffff", "N"),
    "Tailwind": ("#0f172a", "#38bdf8", "≈"),
    "HTML": ("#e34f26", "#ffffff", "5"),
    "Node.js": ("#1b2a1c", "#5fa04e", "JS"),
    "FastAPI": ("#009688", "#ffffff", "⚡"),
    "Django": ("#092e20", "#44b78b", "dj"),
    "Express": ("#161b22", "#f0f6fc", "ex"),
    "Postgres": ("#336791", "#ffffff", "PG"),
    "MySQL": ("#00758f", "#f29111", "SQL"),
    "SQLite": ("#0f4c81", "#8fd3ff", "DB"),
    "Git": ("#f05032", "#ffffff", "⌥"),
}


def esc(val: object) -> str:
    return html.escape(str(val), quote=True)


def fmt_date_short(iso_date: str) -> str:
    dt = datetime.strptime(iso_date, "%Y-%m-%d")
    return dt.strftime("%b %-d")


def render_portrait(portrait: dict, ox: int, oy: int, shape: str = "rounded") -> str:
    grid = portrait["grid"]
    size = portrait["size"]
    sq = 3.8
    gap = 0.5
    step = sq + gap
    total_w = size * step - gap
    cx = ox + total_w / 2
    cy = oy + total_w / 2

    parts = [
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="128" fill="url(#portraitGlow)" class="anim-fade" style="animation-delay:0.05s"/>'
    ]
    if shape == "circle":
        parts.append(
            f'<clipPath id="portraitClip"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{total_w / 2:.1f}"/></clipPath>'
        )
    else:
        parts.append(
            f'<clipPath id="portraitClip"><rect x="{ox}" y="{oy}" width="{total_w:.1f}" height="{total_w:.1f}" rx="28"/></clipPath>'
        )

    rects: list[str] = []
    for r in range(size):
        for c in range(size):
            lvl = grid[r][c]
            if lvl == 0:
                continue
            color = SHADES[lvl - 1]
            x = ox + c * step
            y = oy + r * step
            delay = 0.04 + (r + c) * 0.005
            rects.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{sq}" height="{sq}" rx="0.9" '
                f'fill="{color}" class="anim-pop" style="animation-delay:{delay:.3f}s"/>'
            )

    parts.append('<g clip-path="url(#portraitClip)">' + "".join(rects) + "</g>")
    if shape == "circle":
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{total_w / 2:.1f}" fill="none" stroke="{SHADES[1]}" stroke-width="1.5" opacity="0.7"/>'
        )
    else:
        parts.append(
            f'<rect x="{ox}" y="{oy}" width="{total_w:.1f}" height="{total_w:.1f}" rx="28" fill="none" stroke="{SHADES[1]}" stroke-width="1" opacity="0.45"/>'
        )
    return "\n  ".join(parts)


def render_pixel_name(name: str, ox: int, oy: int) -> str:
    sq = 9
    gap = 2
    step = sq + gap
    parts: list[str] = []
    cur_col = 0
    for ch in name.upper():
        glyph = PIXEL_FONT.get(ch, PIXEL_FONT[" "])
        cols = len(glyph[0])
        for r in range(7):
            for c in range(cols):
                x = ox + (cur_col + c) * step
                y = oy + r * step
                if glyph[r][c] == "1":
                    shade = SHADES[1 + ((r * 3 + c + cur_col) % 3)]
                    delay = 0.08 + (cur_col + c) * 0.014 + r * 0.015
                    parts.append(
                        f'<rect x="{x}" y="{y}" width="{sq}" height="{sq}" rx="2" '
                        f'fill="{shade}" class="anim-pop" style="animation-delay:{delay:.3f}s"/>'
                    )
                else:
                    parts.append(
                        f'<rect x="{x}" y="{y}" width="{sq}" height="{sq}" rx="2" fill="{DIM}"/>'
                    )
        cur_col += cols + 1
    return "\n  ".join(parts)


def render_selected_work(items: list[tuple[str, str, str]], oy: int) -> str:
    parts = [
        f'<line x1="36" y1="{oy}" x2="924" y2="{oy}" stroke="{BORDER}" stroke-width="1"/>',
        f'<rect x="36" y="{oy + 28}" width="8" height="8" rx="1.5" fill="{SHADES[2]}"/>',
        f'<text x="52" y="{oy + 36}" class="sec-title" fill="{SHADES[3]}">SELECTED WORK</text>',
        f'<text x="640" y="{oy + 36}" class="sec-sub" fill="{MUTED}">FEATURES</text>',
    ]
    row_h = 36
    first_y = oy + 68
    last_y = first_y + (len(items) - 1) * row_h
    parts.append(
        f'<line x1="40" y1="{first_y}" x2="40" y2="{last_y}" stroke="{SHADES[1]}" stroke-width="1.5"/>'
    )
    for idx, (title, desc, feat) in enumerate(items):
        ry = first_y + idx * row_h
        delay = 0.75 + idx * 0.12
        if idx == 0:
            node = f'<rect x="36" y="{ry - 4}" width="8" height="8" rx="1.5" fill="{BG}" stroke="{SHADES[3]}" stroke-width="2"/>'
        else:
            node = f'<rect x="36" y="{ry - 4}" width="8" height="8" rx="1.5" fill="{SHADES[2]}"/>'
        parts.append(
            f'<g class="anim-row" style="animation-delay:{delay:.2f}s">'
            f"{node}"
            f'<text x="64" y="{ry + 4}" class="work-title" fill="{TEXT}">{esc(title)}</text>'
            f'<text x="315" y="{ry + 4}" class="work-desc" fill="{MUTED}">{esc(desc)}</text>'
            f'<text x="640" y="{ry + 4}" class="work-desc" fill="{MUTED}">{esc(feat)}</text>'
            f"</g>"
        )
    return "\n  ".join(parts)


def render_stack(stack: list[str], oy: int) -> str:
    stack_icons = json.loads(STACK_ICONS_PATH.read_text(encoding="utf-8")) if STACK_ICONS_PATH.exists() else {}
    parts = [
        f'<line x1="36" y1="{oy}" x2="924" y2="{oy}" stroke="{BORDER}" stroke-width="1"/>',
        f'<rect x="36" y="{oy + 28}" width="8" height="8" rx="1.5" fill="{SHADES[2]}"/>',
        f'<text x="52" y="{oy + 36}" class="sec-title" fill="{SHADES[3]}">LANGUAGES &amp; STACK</text>',
    ]
    cols = 8
    col_w = 112
    row_h = 84
    start_x = 86
    start_y = oy + 78
    for idx, tool in enumerate(stack[:16]):
        r = idx // cols
        c = idx % cols
        cx = start_x + c * col_w
        cy = start_y + r * row_h
        delay = 1.05 + idx * 0.04
        icon_data = stack_icons.get(tool)
        if icon_data:
            # Simple Icons viewBox is 0 0 24 24; scale 1.45 -> ~34.8px icon centered at (cx, cy)
            scale = 1.45
            tx = cx - (12 * scale)
            ty = cy - (12 * scale)
            icon_el = (
                f'<g transform="translate({tx:.2f},{ty:.2f}) scale({scale})">'
                f'<path d="{esc(icon_data["path"])}" fill="{icon_data["color"]}"/>'
                f'</g>'
            )
        else:
            bg_col, fg_col, glyph = STACK_BRANDS.get(tool, ("#21262d", "#f0f6fc", tool[:2].upper()))
            icon_el = (
                f'<rect x="{cx - 18}" y="{cy - 18}" width="36" height="36" rx="8" fill="{bg_col}" stroke="#30363d" stroke-width="1"/>'
                f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" class="stack-glyph" fill="{fg_col}">{esc(glyph)}</text>'
            )
        parts.append(
            f'<g class="anim-pop" style="animation-delay:{delay:.2f}s">'
            f'{icon_el}'
            f'<text x="{cx}" y="{cy + 36}" text-anchor="middle" class="stack-label" fill="{MUTED}">{esc(tool)}</text>'
            f"</g>"
        )
    return "\n  ".join(parts)


def render_activity(snapshot: dict, oy: int) -> str:
    date_range = f"{fmt_date_short(snapshot['start_date']).upper()} – {fmt_date_short(snapshot['end_date']).upper()}, {snapshot['end_date'][:4]}"
    parts = [
        f'<line x1="36" y1="{oy}" x2="924" y2="{oy}" stroke="{BORDER}" stroke-width="1"/>',
        f'<rect x="36" y="{oy + 28}" width="8" height="8" rx="1.5" fill="{SHADES[2]}"/>',
        f'<text x="52" y="{oy + 36}" class="sec-title" fill="{SHADES[3]}">PUBLIC ACTIVITY</text>',
        f'<text x="924" y="{oy + 36}" text-anchor="end" class="sec-sub" fill="{MUTED}">{esc(date_range)}</text>',
    ]
    metrics = [
        ("Commits", snapshot["commits"], "○"),
        ("Pull requests", snapshot["pull_requests"], "⎇"),
        ("Issues", snapshot["issues"], "◎"),
        ("Repos created", snapshot["repos_created"], "▣"),
    ]
    col_w = 222
    for idx, (label, val, icon) in enumerate(metrics):
        x = 36 + idx * col_w
        if idx > 0:
            parts.append(f'<line x1="{x - 16}" y1="{oy + 64}" x2="{x - 16}" y2="{oy + 132}" stroke="{BORDER}" stroke-width="1"/>')
        delay = 1.45 + idx * 0.08
        parts.append(
            f'<g class="anim-row" style="animation-delay:{delay:.2f}s">'
            f'<text x="{x}" y="{oy + 94}" class="act-icon" fill="{SHADES[3]}">{esc(icon)}</text>'
            f'<text x="{x + 28}" y="{oy + 98}" class="act-num" fill="{TEXT}">{val:,}</text>'
            f'<text x="{x}" y="{oy + 126}" class="act-label" fill="{MUTED}">{esc(label)}</text>'
            f"</g>"
        )
    return "\n  ".join(parts)


def render_bottom_split(snapshot: dict, oy: int) -> str:
    parts = [
        f'<line x1="36" y1="{oy}" x2="924" y2="{oy}" stroke="{BORDER}" stroke-width="1"/>',
        # Left: Languages Most Used
        f'<rect x="36" y="{oy + 28}" width="8" height="8" rx="1.5" fill="{SHADES[2]}"/>',
        f'<text x="52" y="{oy + 36}" class="sec-title" fill="{SHADES[3]}">LANGUAGES MOST USED</text>',
        # Right: Contributions
        f'<rect x="500" y="{oy + 28}" width="8" height="8" rx="1.5" fill="{SHADES[2]}"/>',
        f'<text x="516" y="{oy + 36}" class="sec-title" fill="{SHADES[3]}">CONTRIBUTIONS</text>',
    ]

    # 16x16 waffle chart (256 cells)
    langs = snapshot["languages"]
    waffle_colors_map = [SHADES[3], SHADES[2], SHADES[1], SHADES[0], "#30363d"]
    cells: list[str] = []
    counts = [round((lang["pct"] / 100.0) * 256) for lang in langs]
    diff = 256 - sum(counts)
    if counts:
        counts[0] = max(0, counts[0] + diff)
    for idx, cnt in enumerate(counts):
        color = waffle_colors_map[min(idx, len(waffle_colors_map) - 1)]
        cells.extend([color] * max(0, cnt))
    cells = (cells + ["#30363d"] * 256)[:256]

    wx0, wy0 = 36, oy + 62
    for i in range(256):
        r = i // 16
        c = i % 16
        x = wx0 + c * 12
        y = wy0 + r * 12
        delay = 1.65 + (r + c) * 0.015
        parts.append(
            f'<rect x="{x}" y="{y}" width="10" height="10" rx="2" fill="{cells[i]}" '
            f'class="anim-pop" style="animation-delay:{delay:.3f}s"/>'
        )

    # Language legend
    for idx, lang in enumerate(langs[:5]):
        ly = wy0 + 18 + idx * 36
        color = waffle_colors_map[min(idx, len(waffle_colors_map) - 1)]
        parts.append(
            f'<rect x="252" y="{ly - 9}" width="10" height="10" rx="2" fill="{color}"/>'
            f'<text x="272" y="{ly}" class="lang-name" fill="{MUTED}">{esc(lang["name"])}</text>'
            f'<text x="436" y="{ly}" text-anchor="end" class="lang-pct" fill="{TEXT}">{lang["pct"]:.1f}%</text>'
        )

    parts.append(
        f'<text x="36" y="{oy + 292}" class="foot" fill="{MUTED}">By code bytes in public, non-fork repos</text>'
    )

    # Right: Total contributions + 10-week calendar + streak
    total_str = f"{snapshot['total_contributions']:,}"
    parts.append(
        f'<text x="500" y="{oy + 84}" class="big-contrib" fill="{TEXT}">{esc(total_str)}</text>'
        f'<text x="615" y="{oy + 84}" class="foot" fill="{MUTED}">this year</text>'
    )

    last_70 = snapshot["days"][-70:]
    # Group into columns by Sunday-aligned weeks
    cols: list[list[dict]] = []
    cur_col: list[dict] = []
    for d in last_70:
        if d["weekday"] == 0 and cur_col:
            cols.append(cur_col)
            cur_col = []
        cur_col.append(d)
    if cur_col:
        cols.append(cur_col)
    cols = cols[-10:]

    cal_x0, cal_y0 = 500, oy + 114
    cal_colors = [DIM, SHADES[0], SHADES[1], SHADES[2], SHADES[3]]
    for c_idx, col in enumerate(cols):
        for d in col:
            r = d["weekday"]
            x = cal_x0 + c_idx * 19
            y = cal_y0 + r * 19
            color = cal_colors[min(d["level"], 4)]
            delay = 1.8 + c_idx * 0.03 + r * 0.02
            parts.append(
                f'<rect x="{x}" y="{y}" width="15" height="15" rx="3" fill="{color}" '
                f'class="anim-pop" style="animation-delay:{delay:.3f}s"/>'
            )

    # Streak & active days
    parts.append(
        f'<text x="720" y="{oy + 148}" class="streak-num" fill="{SHADES[3]}">{snapshot["current_streak"]} days</text>'
        f'<text x="720" y="{oy + 168}" class="foot" fill="{MUTED}">Current streak</text>'
        f'<text x="720" y="{oy + 206}" class="streak-num" fill="{SHADES[3]}">{snapshot["active_days"]} days</text>'
        f'<text x="720" y="{oy + 226}" class="foot" fill="{MUTED}">Active this year</text>'
    )

    cal_start = fmt_date_short(cols[0][0]["date"]) if cols and cols[0] else ""
    cal_end = fmt_date_short(cols[-1][-1]["date"]) if cols and cols[-1] else ""
    parts.append(
        f'<text x="500" y="{oy + 292}" class="foot" fill="{MUTED}">{esc(cal_start)} – {esc(cal_end)}</text>'
        f'<text x="760" y="{oy + 292}" class="foot" fill="{MUTED}">Less</text>'
    )
    for lvl, color in enumerate(cal_colors):
        parts.append(
            f'<rect x="{796 + lvl * 16}" y="{oy + 281}" width="12" height="12" rx="2" fill="{color}"/>'
        )
    parts.append(f'<text x="884" y="{oy + 292}" class="foot" fill="{MUTED}">More</text>')

    return "\n  ".join(parts)


def render_buttons() -> None:
    BUTTONS_DIR.mkdir(parents=True, exist_ok=True)
    for slug, label, _url in CONFIG["BUTTONS"]:
        w = max(124, len(label) * 9 + 46)
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="34" viewBox="0 0 {w} 34" role="img" aria-label="{esc(label)}">
  <title>{esc(label)}</title>
  <desc>Link button for {esc(label)}</desc>
  <style>
    .btn-label {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; font-size: 12px; font-weight: 600; }}
  </style>
  <rect x="0.5" y="0.5" width="{w - 1}" height="33" rx="8" fill="{DIM}" stroke="#30363d" stroke-width="1"/>
  <rect x="14" y="13" width="8" height="8" rx="2" fill="{SHADES[3]}"/>
  <text x="30" y="21" class="btn-label" fill="{TEXT}">{esc(label)}</text>
</svg>
"""
        (BUTTONS_DIR / f"{slug}.svg").write_text(svg, encoding="utf-8")


def build_svg(snapshot: dict, portrait: dict, shape: str = "rounded") -> str:
    eyebrow = f"{CONFIG['DISPLAY_HANDLE'].upper()} / {CONFIG['CITY']}"
    role_line = f"{CONFIG['FULL_NAME']} / {CONFIG['ROLE']}"
    affil_line = CONFIG["AFFILIATION"]
    bio_line_1 = "B.Sc. IT student building AI web platforms, ERP analytics, and full-stack SaaS."
    bio_line_2 = "Shipping Next.js, Python, SQL, and Power BI systems from Mumbai, India."

    portrait_svg = render_portrait(portrait, ox=42, oy=34, shape=shape)
    name_svg = render_pixel_name(CONFIG["PIXEL_NAME"], ox=296, oy=68)
    work_svg = render_selected_work(CONFIG["SELECTED_WORK"], oy=340)
    stack_svg = render_stack(CONFIG["STACK"], oy=600)
    activity_svg = render_activity(snapshot, oy=854)
    bottom_svg = render_bottom_split(snapshot, oy=1024)

    card_rx = 22 if shape == "rounded" else 20

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="card-title card-desc">
  <title id="card-title">{esc(CONFIG['FULL_NAME'])} — GitHub Profile Card</title>
  <desc id="card-desc">Animated pixel-art GitHub profile summary for {esc(CONFIG['USERNAME'])} showing selected work, stack, {snapshot['total_contributions']} contributions, and language share.</desc>
  <defs>
    <radialGradient id="portraitGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{SHADES[2]}" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="{BG}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
    text {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    .eyebrow {{ font-size: 12px; letter-spacing: 0.08em; }}
    .role-main {{ font-size: 16px; font-weight: 700; }}
    .role-affil {{ font-size: 14px; font-weight: 600; }}
    .bio-line {{ font-size: 12px; }}
    .sec-title {{ font-size: 12px; font-weight: 700; letter-spacing: 0.1em; }}
    .sec-sub {{ font-size: 11px; letter-spacing: 0.08em; }}
    .work-title {{ font-size: 13px; font-weight: 700; }}
    .work-desc {{ font-size: 13px; }}
    .stack-glyph {{ font-size: 13px; font-weight: 700; }}
    .stack-label {{ font-size: 11px; }}
    .act-icon {{ font-size: 20px; }}
    .act-num {{ font-size: 28px; font-weight: 700; }}
    .act-label {{ font-size: 12px; }}
    .lang-name {{ font-size: 13px; }}
    .lang-pct {{ font-size: 13px; font-weight: 700; }}
    .big-contrib {{ font-size: 30px; font-weight: 700; }}
    .streak-num {{ font-size: 18px; font-weight: 700; }}
    .foot {{ font-size: 11px; }}

    @media (prefers-reduced-motion: no-preference) {{
      @keyframes popIn {{
        0% {{ opacity: 0; transform: scale(0.5); }}
        100% {{ opacity: 1; transform: scale(1); }}
      }}
      @keyframes rowIn {{
        0% {{ opacity: 0; transform: translateY(6px); }}
        100% {{ opacity: 1; transform: translateY(0); }}
      }}
      @keyframes fadeIn {{
        0% {{ opacity: 0; }}
        100% {{ opacity: 1; }}
      }}
      .anim-pop {{
        transform-box: fill-box;
        transform-origin: center;
        opacity: 0;
        animation: popIn 0.35s cubic-bezier(0.22, 1, 0.36, 1) forwards;
      }}
      .anim-row {{
        opacity: 0;
        animation: rowIn 0.4s ease-out forwards;
      }}
      .anim-fade {{
        opacity: 0;
        animation: fadeIn 0.5s ease-out forwards;
      }}
    }}
  </style>

  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="{card_rx}" fill="{BG}" stroke="{BORDER}" stroke-width="1"/>

  <!-- Header -->
  {portrait_svg}
  <text x="296" y="46" class="eyebrow" fill="{MUTED}">{esc(eyebrow)}</text>
  {name_svg}
  <text x="296" y="182" class="role-main" fill="{TEXT}">{esc(role_line)}</text>
  <text x="296" y="208" class="role-affil" fill="{SHADES[3]}">{esc(affil_line)}</text>
  <text x="296" y="242" class="bio-line" fill="{MUTED}">{esc(bio_line_1)}</text>
  <text x="296" y="264" class="bio-line" fill="{MUTED}">{esc(bio_line_2)}</text>

  <!-- Sections -->
  {work_svg}
  {stack_svg}
  {activity_svg}
  {bottom_svg}
</svg>
"""


def main() -> None:
    snapshot = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
    portrait = json.loads(PORTRAIT_PATH.read_text(encoding="utf-8"))

    svg_rounded = build_svg(snapshot, portrait, shape="rounded")
    svg_circle = build_svg(snapshot, portrait, shape="circle")

    CARD_SVG_PATH.write_text(svg_rounded, encoding="utf-8")
    (REPO_ROOT / "card-rounded.svg").write_text(svg_rounded, encoding="utf-8")
    (REPO_ROOT / "card-circle.svg").write_text(svg_circle, encoding="utf-8")
    render_buttons()
    print(f"Wrote card.svg, card-rounded.svg, card-circle.svg and {len(CONFIG['BUTTONS'])} button SVGs")


if __name__ == "__main__":
    main()
