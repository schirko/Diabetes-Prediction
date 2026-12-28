"""Keeps docs/DISASTER_RECOVERY.md honest: what the project runs, keeps outside Git, reads from the environment and downloads
must all be named in it. If one of these fails, update the runbook in the same commit."""

import re

from src.data import ROOT

DOC = (ROOT / "docs" / "DISASTER_RECOVERY.md").read_text(encoding="utf-8")


def _readme_commands():
    block = (ROOT / "README.md").read_text(encoding="utf-8")
    run = block[block.index("## Run it") : block.index("## Limits")]
    return [
        line.split("#")[0].strip() for line in run.splitlines() if line.strip().startswith(("python", "pip", "mlflow"))
    ]


def test_every_readme_command_is_in_the_runbook():
    for cmd in _readme_commands():
        key = re.sub(r"\s+", " ", cmd)
        if key.startswith("pip install"):  # the runbook installs from the lock file or requirements.txt
            assert "pip install -r requirements" in DOC
        elif key.startswith("mlflow ui"):  # browsing past runs is optional and covered by the run-history row
            assert "mlflow.db" in DOC
        else:
            assert key in DOC, f"README command not in docs/DISASTER_RECOVERY.md: {key}"


def test_every_git_ignored_item_is_in_the_runbook():
    ignored = [
        ln.strip()
        for ln in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.startswith("#")
    ]
    skip = {"__pycache__/", ".pytest_cache/", ".ipynb_checkpoints/", ".idea/"}  # tool caches, nothing to recover
    for item in ignored:
        if item in skip:
            continue
        name = item.rstrip("/")
        assert name in DOC, f".gitignore item not in docs/DISASTER_RECOVERY.md: {item}"


def test_every_environment_setting_is_in_the_runbook():
    used = set()
    for path in list((ROOT / "src").glob("*.py")) + list((ROOT / "tools").glob("*.py")):
        text = path.read_text(encoding="utf-8")
        used |= set(re.findall(r'environ(?:\.get)?\(?\[?["\']([A-Z_]{3,})["\']', text))
        used |= set(re.findall(r'getenv\(["\']([A-Z_]{3,})["\']', text))
    used |= set(re.findall(r"^([A-Z_]{3,})=", (ROOT / ".env.example").read_text(encoding="utf-8"), re.M))
    assert "SITE_DIR" in used
    for name in used:
        assert name in DOC, f"environment setting not in docs/DISASTER_RECOVERY.md: {name}"


def test_every_outside_data_file_is_in_the_runbook():
    text = (ROOT / "src" / "external.py").read_text(encoding="utf-8")
    codes = set(re.findall(r'\br\("([A-Z]{3,5})"\)', text))
    for group in re.findall(r"for name in \[([^\]]+)\]", text):
        codes |= set(re.findall(r'"([A-Z]{3,5})"', group))
    assert {"DEMO", "OGTT", "BMX", "BPX", "RHQ", "GHB", "DIQ"} <= codes
    for code in codes:
        assert f"{code}_H.xpt" in DOC, f"outside data file not in docs/DISASTER_RECOVERY.md: {code}_H.xpt"
    assert "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/" in DOC


def test_pieces_that_must_stay_in_the_runbook():
    for must in [
        "ci.yml",
        "requirements-lock.txt",
        "tools/freeze_lock.py",
        "scott/diabetes-prediction",
        "Disaster-Recovery.md",
        "Last reviewed",
        "deck/dist",
        "playwright install chromium",
    ]:
        assert must in DOC, must
    for path in ["reports/metrics.json", "data/diabetes.csv", "data/nhanes_women.csv"]:
        assert (ROOT / path).exists(), path


def test_lock_file_covers_the_requirements_once_it_exists():
    lock = ROOT / "requirements-lock.txt"
    if not lock.exists():  # created by tools/freeze_lock.py at the end of a milestone
        import pytest

        pytest.skip("requirements-lock.txt not created yet (run python tools/freeze_lock.py)")
    locked = {
        re.split(r"[=<>@ ]", ln, maxsplit=1)[0].lower().replace("_", "-")
        for ln in lock.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.startswith("#")
    }
    wanted = {
        ln.strip().lower().replace("_", "-")
        for ln in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.startswith("#")
    }
    missing = wanted - locked
    assert not missing, f"requirements-lock.txt is missing: {sorted(missing)}"
