# Fallback guide: rebuilding the code and local setup of Diabetes Prediction

*Written after the fact (2026-12-30): records the project as it is.* How to get from a new, empty PC to a running project: clone, Python, virtual environment, install, settings, run, test. Everything outside the PC (the Schirko site, the VPS, DNS, the GitHub account) is in [DISASTER_RECOVERY.md](DISASTER_RECOVERY.md), which also covers losing the published page and getting the same numbers back. The server itself is in IntelliDec Desk's `Shared-Infrastructure-Recovery.md`.

This file keeps no secrets. The project has none; its one setting, `SITE_DIR`, is a folder path (see step 5).

## What you need first

| Need | Notes |
|---|---|
| Windows PC with a `B:` drive (or edit the paths below) | The project folder is `B:\Development\Python\Diabetes-Prediction`; the site repository is `B:\Development\Python\Schirko` |
| Git, and a GitHub login | The code is `github.com/schirko/Diabetes-Prediction`; the page is built into `github.com/schirko/Schirko` |
| Python 3.14 | The version the 185 pinned packages in `requirements-lock.txt` were frozen from (3.14.7). GitHub Actions uses 3.12 |
| PyCharm (optional) | The owner runs the notebooks in it |
| Gitleaks (for the commit checks) | Installed once with `winget install Gitleaks.Gitleaks` |

## Steps

1. **Clone both repositories.**
   ```powershell
   git clone https://github.com/schirko/Diabetes-Prediction.git B:\Development\Python\Diabetes-Prediction
   git clone https://github.com/schirko/Schirko.git B:\Development\Python\Schirko
   ```
2. **Create the virtual environment and install.** The environment is never copied between folders: it stores its own path.
   ```powershell
   cd B:\Development\Python\Diabetes-Prediction
   py -3.14 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   python -m pip install -r requirements-lock.txt
   python -m pip install -r requirements-dev.txt
   ```
   If the lock file won't install (a different Python, or a withdrawn package), install `requirements.txt` instead and follow DISASTER_RECOVERY.md section 7 to check the numbers.
3. **Presentation tools (only to rebuild the deck).** `python -m playwright install chromium`. The finished deck is committed in `deck/dist/`, so the site build needs no browser.
4. **Point PyCharm at the environment.** Settings, Project, Python Interpreter, choose `B:\Development\Python\Diabetes-Prediction\.venv\Scripts\python.exe`. The `ipykernel` package is installed, so notebooks run in PyCharm with that interpreter.
5. **Create the settings file.** Copy `.env.example` to `.env`. It holds two lines: `SITE_DIR`, the folder the page is written to, and `NOTEBOOK_LABEL`, printed by each notebook's first cell (standard 3.14). It (`B:\Development\Python\Schirko\scott\diabetes-prediction`). Change it only if the Schirko folder is elsewhere. `.env` is git-ignored.
6. **Install the commit checks (coding baseline).**
   ```powershell
   winget install Gitleaks.Gitleaks
   python -m pre_commit install
   ```
   Open a new terminal after installing Gitleaks, then check `gitleaks version`. The hooks call `.venv/Scripts/python.exe` by path, so the environment must be named `.venv` and sit in the project folder. `.pre-commit-config.yaml` excludes `Diabetes.ipynb` (the original notebook, kept unchanged).
7. **Check it all works.**
   ```powershell
   python -m pytest -q
   ```
   Every test passes; none needs the raw NHANES files. (37 tests when this guide was written.)
8. **Run it.** The commands, in the order they depend on each other:
   | Command | What it does | Takes about |
   |---|---|---|
   | `python -m src.evaluate` | Scores every model and writes `reports/`; starts a new MLflow history in `mlflow.db` | 4 minutes |
   | `python -m src.run_notebooks` | Re-runs the 11 notebooks top to bottom | several minutes |
   | `python -m src.build_site` | Writes the page into `SITE_DIR` (wipes it first) | under a minute |
   | `python -m deck.build` | Rebuilds the presentation in `deck/dist/` (needs Chromium, step 3) | a few minutes |
   | `mlflow ui --backend-store-uri sqlite:///mlflow.db` | Browse past evaluation runs | |

   The committed `reports/` already hold the results, so a clone can build the page without running `evaluate`.
9. **Things that exist only on the old PC** (git-ignored): `data/nhanes/` (raw CDC files, only needed to rebuild `data/nhanes_women.csv`), `mlflow.db` and `mlartifacts/` (run history, not recoverable), `archive/` and `notes/` (the owner's old copies and notes). DISASTER_RECOVERY.md section 1 lists them and what to do about each.

## Scripts that build published output

A clone alone can rebuild every published file with these (all are in the repository):

| Script | What it builds |
|---|---|
| `src/build_site.py` (`python -m src.build_site`) | The project page, the documents list, the notebook pages and the notebook index, written into `SITE_DIR` |
| `src/run_notebooks.py` | The outputs saved inside the 11 notebooks |
| `tools/make_notebooks.py` | The notebooks' structure and text (the scaffold) |
| `deck/build` (`python -m deck.build`) | The 12-slide deck: HTML, PDF, PowerPoint and slide images in `deck/dist/` |
| `tools/freeze_lock.py` | `requirements-lock.txt` |
| `src/evaluate.py` | Every number in `reports/` |

## If the project folder is renamed or moved

1. Delete `.venv` and rebuild it from the new folder (steps 2 and 3); the `.exe` launchers inside it keep the old path.
2. Point PyCharm's interpreter at the new `.venv` (step 4).
3. Update the tools that use the folder path: IntelliDec Desk's `projects.json`, the local backup job, and the Claude project's instructions.
4. Re-run `python -m pre_commit install` (step 6).
5. `.env`'s `SITE_DIR` only changes if the Schirko folder moved, not this one.
6. Run `python -m pytest -q`.
MLflow's old run history may refer to the old path; it is disposable (a new evaluation starts a new history).

## If something goes wrong

| Symptom | Likely cause and fix |
|---|---|
| `pip install -r requirements-lock.txt` fails | Python version differs, or a package was withdrawn: use `requirements.txt`, then DISASTER_RECOVERY.md section 7 |
| Commit stops with "gitleaks not found" | Gitleaks isn't installed or the terminal is older than the install: step 6 |
| Hooks fail with "python.exe not found" | The environment isn't `.venv` in the project folder: step 2 |
| `build_site` stops naming a missing chart, an unfilled `{{token}}` or out-of-date `reports/` | Fix what it names; if `reports/` is missing, run `python -m src.evaluate` first |
| A test on the documents fails | A command, ignored file or setting was added without updating DISASTER_RECOVERY.md (its section 9) |

Last reviewed: 2026-12-30. Update this file whenever setup changes (a new package, command, setting or tool).
