# Training guide: running Diabetes Prediction from a known-good state

*Written after the fact (2026-12-30): records how the project is run today.* Step by step, for someone who already has the project working. Starting from nothing is the [Fallback-Guide.md](Fallback-Guide.md); losing the published page or the server is [DISASTER_RECOVERY.md](DISASTER_RECOVERY.md).

Every command below runs in PowerShell from the project folder, after the environment is activated:

```powershell
cd B:\Development\Python\Diabetes-Prediction
.\.venv\Scripts\Activate.ps1
```

## 1. Check you are in a known-good state

```powershell
git status -sb
python -m pytest -q
```

Expect: a clean working tree on `master`, and every test passing (37 when this guide was written). If anything fails, stop and fix that first; nothing below is safe to trust on a broken base.

## 2. Settings

One setting, in `.env` (git-ignored; copy `.env.example` if it's missing): `SITE_DIR`, the folder the page is written to, normally `B:\Development\Python\Schirko\scott\diabetes-prediction`. There are no passwords, keys or tokens in this project.

## 3. The everyday loop

1. **Change the code or a document.**
   - Method code lives in `src/`; page layout in `site_template/index.html`; notebook text in `tools/make_notebooks.py`; documents in `docs/`.
   - Never edit the generated site, `deck/dist/`, or `reports/` by hand: they are rebuilt.
2. **Run the tests for what you changed**, then the full suite before a push.
   ```powershell
   python -m pytest -q
   ```
3. **If the method or the numbers changed**, re-score and re-run (about 4 minutes, then several):
   ```powershell
   python -m src.evaluate
   python -m src.run_notebooks
   ```
   Then `git diff reports/metrics.json`. A change in the last decimal is normal; a bigger change needs an explanation in `docs/DECISIONS.md` before it is committed.
4. **If the slides depend on a changed number**, rebuild the deck (needs `python -m playwright install chromium` once):
   ```powershell
   python -m deck.build
   ```
   It stops if a number no longer matches the values quoted in `docs/FINDINGS.md`.
5. **Build the page.**
   ```powershell
   python -m src.build_site
   ```
   Expect "Site written to ..." with the `SITE_DIR` folder and about 52 files. The build wipes `SITE_DIR` and refuses to run if a chart is missing, a `{{token}}` is unfilled or `reports/` is out of date.
6. **Commit and push this project** (the commit runs the checks: Ruff, gitleaks and the notebook check; the push runs the tests).
   ```powershell
   git add -A
   git commit -m "What changed and why"
   git push
   ```
   Do not skip the checks (`--no-verify`) unless there is a reason, and if you do, say why in the commit message and the Development Guide's change log.
7. **Publish the page.** The generated files go into the Schirko repository, and only that folder is added:
   ```powershell
   cd B:\Development\Python\Schirko
   git status -sb
   git add scott/diabetes-prediction
   git commit -m "Diabetes page: rebuilt"
   git push
   ```
   Leave out anything else in that repository's status (PyCharm's `.idea`, its own baseline files). Coolify redeploys on the push.
8. **Check the live page** after the deploy finishes (a minute or two):
   ```powershell
   curl.exe -s -o NUL -w "%{http_code}`n" https://schirko.com/scott/diabetes-prediction/
   curl.exe -s -o NUL -w "%{http_code}`n" https://schirko.com/scott/diabetes-prediction/docs/ENHANCEMENTS_AND_BUGS.html
   curl.exe -s -o NUL -w "%{http_code}`n" https://schirko.com/scott/diabetes-prediction/docs/Security.html
   ```
   Expect 200, 200 and 404. The 404 is deliberate: Security.md is not published. Then open the page in a private window: the back-to-portfolio bar is at the top, the risk meter moves with the sliders, the 17% cut-off is the default.

## 4. Rules the published page must keep

The build does these; the tests and the Schirko site check them. See DISASTER_RECOVERY.md section 5, B4.
- Every page links `/scott/backbar.css` and starts with the portfolio's back bar.
- Shared files use absolute `/scott/...` paths.
- `noindex` on every page.
- Never edit `scott/index.html` or `backbar.css`; the portfolio project owns them. A change to this project's card is written as text and handed to that project.
- The documents that are published are the list `DOCS` in `src/build_site.py`. Security.md, Fallback-Guide.md, Training-Guide.md, Learning-Guide.md, Project-Brief.md and Technical-Design.md are not in it, because the site folder is public. Add a document to that list only on purpose.

## 5. Adding a milestone or a finding

1. Add the row to `docs/MILESTONES.md` and to `docs/Site-Milestones.md` (same status and date; a test to keep them in step is E54).
2. Open items go on the task list, `docs/ENHANCEMENTS_AND_BUGS.md`; finished ones move to its Closed table with the date.
3. Record each decision in `docs/DECISIONS.md` (next D number) and, if it shapes the structure, in the Development Guide's Decisions table.
4. A new notebook is added in `tools/make_notebooks.py`, then run by `src.run_notebooks`. The standard asks a notebook's first code cell to print a label from `.env` (never the computer's name), the Python version and the date it ran; the existing notebooks don't yet (E71), so give new ones that cell.
5. A new command, package, ignored file, setting or outside data file goes into DISASTER_RECOVERY.md in the same commit (a test fails otherwise).

## 6. Upkeep

Each one done is logged in the Development Guide's change log, with what was checked.

### Monthly

| Job | How |
|---|---|
| Dependency check | `python -m pip_audit -r requirements-lock.txt` and `python -m pip_audit -r requirements-dev.txt`. Read each finding: update the package if a fixed version exists (then `python tools/freeze_lock.py`, the full tests, and `python -m src.evaluate` per DISASTER_RECOVERY.md section 7), or write down why it can't be reached |
| Notebooks still run | `python baseline\rerun_notebooks.py`. A notebook that can't be re-run is listed in `pyproject.toml` under `[tool.intellidec.baseline] no_rerun` with its reason |
| GitHub alerts | Open the repository's Security tab, Dependabot, and match each alert to the pip-audit result |
| Live checks | The three `curl.exe` lines in section 3, step 8 |
| Backup check | The owner's local backup of the project folder includes the git-ignored items in DISASTER_RECOVERY.md section 1 (`.env`, `archive/`, `notes/`, `mlflow.db`, `data/nhanes/`) |
| Outside data | Check that the CDC's NHANES files address (README, "Limits") still answers, since the table can't be rebuilt without it |

### Quarterly

| Job | How |
|---|---|
| Restore test | Fresh clone, install, tests, page build (DISASTER_RECOVERY.md section 13; the first one is E48). Log the result there |
| Link check | Open the project page's links, the deck files and the repository link |
| Lock file | `python tools/freeze_lock.py` after the monthly updates, then the full tests |
| Hooks | `python -m pre_commit autoupdate`, then a commit to see the checks still pass |

### Yearly

- Read the goals in [Project-Brief.md](Project-Brief.md) section 3 against what happened; decide to keep, extend or retire the project.
- Re-read DISASTER_RECOVERY.md against reality and bump its "Last reviewed" date.
- Check the licence and download pages of the two datasets (NIDDK Pima, CDC NHANES) for any change in terms.

## 7. Using a local AI model

None. The project uses no local or outside AI service; everything is computed by normal code.

## 8. When something goes wrong

| Symptom | Fix |
|---|---|
| A test fails after a package update | Reinstall from `requirements-lock.txt`; the code or a package changed behaviour (DISASTER_RECOVERY.md section 7) |
| `build_site` stops | Read the message; it names the missing chart, token or stale `reports/` |
| The commit is stopped by Ruff | Fix the findings in the files you changed. Old code still has findings (E61) and is fixed only when touched |
| The commit is stopped by gitleaks | Look at the redacted match; remove the secret and rotate it at the service that issued it |
| The live page shows old content | Wait for Coolify, then check the Schirko push really happened (`git log -1` there) |
| `git push` says "failed to push some refs" with no reason | Scroll up: a hook or GitHub printed the reason above that line |
