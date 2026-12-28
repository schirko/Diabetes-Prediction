"""Write requirements-lock.txt: the exact versions installed right now, with the Python version in the header.

Run it from the project's virtual environment after the tests pass (at the end of each milestone):
    python tools/freeze_lock.py
`requirements.txt` says what the project needs; the lock file says which versions were known to give these results. To rebuild
exactly, install from the lock; if that fails on a new machine, install from requirements.txt and compare the results
(docs/DISASTER_RECOVERY.md, section 7).
"""

import datetime
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    frozen = subprocess.run(
        [sys.executable, "-m", "pip", "freeze", "--exclude-editable"], capture_output=True, text=True, check=True
    ).stdout
    header = (
        f"# Exact versions that passed the tests on {datetime.date.today().isoformat()}\n"
        f"# Python {platform.python_version()} on {platform.system()} {platform.machine()}\n"
        "# Refresh with: python tools/freeze_lock.py\n"
    )
    (ROOT / "requirements-lock.txt").write_text(header + frozen, encoding="utf-8")
    print(f"Wrote requirements-lock.txt ({len(frozen.splitlines())} packages, Python {platform.python_version()})")


if __name__ == "__main__":
    main()
