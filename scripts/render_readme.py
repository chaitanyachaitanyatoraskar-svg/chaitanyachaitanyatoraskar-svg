"""Generate README.md with <picture> fallback, accessible plain-text summary, and button SVGs."""

from __future__ import annotations

import json
from pathlib import Path

from config import CONFIG

REPO_ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT_PATH = REPO_ROOT / "data" / "snapshot.json"
README_PATH = REPO_ROOT / "README.md"


def main() -> None:
    snap = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
    langs_text = ", ".join(f"{l['name']} ({l['pct']:.1f}%)" for l in snap["languages"])
    work_lines = "\n".join(f"- **{name}**: {desc} ({tech})" for name, desc, tech in CONFIG["SELECTED_WORK"])
    stack_line = ", ".join(CONFIG["STACK"])

    buttons_html = "\n  ".join(
        f'<a href="{url}"><img src="buttons/{slug}.svg" alt="{label}" /></a>'
        for slug, label, url in CONFIG["BUTTONS"]
    )

    alt_text = (
        f"{CONFIG['FULL_NAME']} — {CONFIG['ROLE']}. "
        f"{snap['total_contributions']} contributions in {snap['end_date'][:4]}."
    )

    readme = f"""<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="card.png" />
    <img src="card.svg" width="960" alt="{alt_text}" />
  </picture>
</p>

<p align="center">
  {buttons_html}
</p>

<details>
  <summary>Plain-text profile summary &amp; numbers ({snap['start_date']} to {snap['end_date']})</summary>

  - **Name &amp; Role:** {CONFIG['FULL_NAME']} (`{CONFIG['DISPLAY_HANDLE']}`) — {CONFIG['ROLE']}, {CONFIG['AFFILIATION']} ({CONFIG['CITY']}).
  - **About:** B.Sc. IT student building AI web platforms, ERP analytics, and full-stack SaaS. Shipping Next.js, Python, SQL, and Power BI systems from Mumbai, India.
  - **Public Activity ({snap['start_date']} to {snap['end_date']}):** {snap['commits']} commits, {snap['pull_requests']} pull requests, {snap['issues']} issues, and {snap['repos_created']} repositories created.
  - **Contributions:** {snap['total_contributions']} total contributions this year, with a current streak of {snap['current_streak']} days and {snap['active_days']} active days out of {snap['total_days']} days.
  - **Languages Most Used (public, non-fork repos):** {langs_text}.
  - **Stack:** {stack_line}.

  **Selected Work**
  {work_lines}

</details>
"""
    README_PATH.write_text(readme, encoding="utf-8")
    print(f"Wrote {README_PATH}")


if __name__ == "__main__":
    main()
