"""Single-command build script: fetch snapshot, render card/buttons/PNG/README, and run checks."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent


def run_step(name: str) -> None:
    print(f"==> Running {name}...")
    res = subprocess.run([sys.executable, str(SCRIPTS_DIR / name)], check=False)
    if res.returncode != 0:
        sys.exit(res.returncode)


def main() -> None:
    for step in ["fetch_snapshot.py", "render_card.py", "render_png.py", "render_readme.py", "check.py"]:
        run_step(step)
    print("All steps completed and verified.")


if __name__ == "__main__":
    main()
