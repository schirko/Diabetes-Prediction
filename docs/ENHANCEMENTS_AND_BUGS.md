# Enhancements and bugs

The one task list for this project. Refer to items by number (E08, B10). Numbers are never reused or renumbered.
Milestones are described in [MILESTONES.md](MILESTONES.md); the Desk's format of them is [Site-Milestones.md](Site-Milestones.md).

**Priority:** High = do next, or it blocks something or carries risk; Medium = planned, matters for the portfolio or for safety; Low = nice to have.
Old items closed before 2026-12-24 show "—" for Priority and, where the date was not written down, for Closed.
An item that needs the owner starts "Owner:". An item that is feedback for IntelliDec Desk starts "Desk:".

Last updated: 2027-01-01

## Open

| # | Type | Description | Priority |
|---|---|---|---|
| E40 | Enhancement | Owner: OK to rename ENHANCEMENTS_AND_BUGS.md to Enhancements-and-Bugs.md (the name the Desk reads). It touches `src/build_site.py`, the page template and links, so it waits for the owner's OK | Medium |
| E41 | Enhancement | Desk: instructions v15 say the owner's name may appear on pages of the employer portfolio, but this project's published docs (docs/*.md) are also its documents and must use "the owner". Suggest the standard say which rule wins for documents published on the portfolio | Low |
| E42 | Enhancement | Desk: the Docs letter lists Docs standard and Instructions lines but not the Security checklist line, while the instructions require all three. Suggest the letter lists all three | Low |
| E43 | Enhancement | Desk: a project that publishes its docs on a public portfolio page needs a rule on which documents stay out of the published list (Security.md, Fallback-Guide.md, Disaster-Recovery.md). Suggest one line in the standard | Medium |
| E44 | Enhancement | Self-host the two page fonts instead of loading them from Google (S24, S40); removes an outside processor | Medium |
| E45 | Enhancement | Move the page's one inline script and one inline style into files so the host can set a strict Content-Security-Policy (S11, S23) | Medium |
| E46 | Enhancement | Raise the image library to a fixed release when one is published, and re-run pip-audit on the lock file monthly (S21) | Low |
| E47 | Enhancement | Dated update run: `pip list --outdated`, raise pins on purpose, run tests, refresh `requirements-lock.txt`, record the date. Also line up the CI Python version (3.12) with the PC (3.14.7) or record why they differ (S20) | Medium |
| E48 | Enhancement | Fresh-clone restore test, dated: clone the repo, install, run the tests and the page build; record the date and result in DISASTER_RECOVERY.md section 13 (S34) | Medium |
| E50 | Enhancement | Owner: list the listening ports on the PC while `mlflow ui` and PyCharm's Jupyter are running, and record only the Python, MLflow and Jupyter lines (S53) | Medium |
| E51 | Enhancement | After the host (Schirko) records its header and TLS checks, re-check this project's pages live and record the date; add a ZAP baseline scan if the host does one (S36) | Low |
| E52 | Enhancement | Names sweep: change the owner's name to "the owner" in this project's documents and README, keeping paths, URLs and account IDs and keeping quoted history as the instructions say (see E41 for the published docs) | Low |
| E53 | Enhancement | Owner: the seven old copies of these documents were in the previous Claude project's files (last updated 2026-11-29) and are out of date; this Project's own files list is empty (checked 2026-12-27). In the old Project, replace each with a one-line pointer to the local file, or delete them | Low |
| E54 | Enhancement | Add a test that keeps Site-Milestones.md in step with MILESTONES.md (same milestones, same status and dates) | Low |
| E61 | Enhancement | Baseline: Ruff reports about 350 findings in old code (mostly style: `dict()` calls, unsorted imports, `zip` without `strict`, unused imports). One low-priority task: fix as files are touched, never in a big rewrite. Re-count after E60 | Low |
| E62 | Enhancement | Run the first monthly routine (`python -m pip_audit -r requirements-lock.txt`, `python -m pip_audit -r requirements-dev.txt`, then `python baseline\rerun_notebooks.py`), log it in the Development Guide, and list any notebook that can't be re-run in `pyproject.toml` with its reason | Medium |
| E63 | Enhancement | Desk: coding baseline item 4 (standard 15) now says "or a lock file, for a project that deploys" and adds pip-audit on dev too. This project uses a lock file and doesn't deploy; the lock-file wording fits. Remaining question: should `requirements.txt` also pin exact versions for a project that doesn't deploy? Currently it's loose. Close when the owner decides | Low |
| E64 | Enhancement | Desk: baseline Ruff rule T20 forbids `print` in app code, but this project's pipeline steps (`src/evaluate.py`, `run_notebooks.py`, `build_site.py`, `deck/`) are command-line programs that report with print. Added per-file ignores in `pyproject.toml` with the reason; suggest the baseline's default ignores say command-line programs outside `scripts/` may print | Low |
| E68 | Enhancement | Desk: coding baseline `.pre-commit-config.yaml` template, add `default_stages: [pre-commit]` (the tests hook already sets `pre-push`). Without it `default_install_hook_types: [pre-commit, pre-push]` also runs Ruff, gitleaks and the notebook check at push, where Ruff fails on old code and gitleaks `--staged` has nothing to scan. Also add an adoption step for excluding a frozen original file (here `Diabetes.ipynb`) from Ruff and the hooks | Medium |
| E69 | Enhancement | Owner: confirm or change the goals and 3, 6 and 12 month measures in Project-Brief.md section 3 (they were proposed after the fact) | Low |
| E70 | Enhancement | DISASTER_RECOVERY.md section 4 (A1 and A2) repeats the new-PC steps now in Fallback-Guide.md; make section 4 short and link to the Fallback Guide for the PC steps, keeping the test in `tests/test_disaster_recovery_doc.py` passing (the standard says not to write the same steps twice) | Low |
| E71 | Enhancement | Standard 3.14 (updated in v15): each notebook's first code cell prints a label from `.env` (never the computer's name), the Python version and the date it ran. The `.env.example` now has `NOTEBOOK_LABEL=Diabetes-Prediction`. Add this cell in `tools/make_notebooks.py`, re-run the notebooks and commit after they run (touches all 11, so do it with the next notebook change) | Low |
| E72 | Bug | Review the 2 moderate Dependabot alerts GitHub reported on 2026-12-30 (repository Security tab, Dependabot). Match them to the first monthly `pip-audit` (E62), raise the affected packages in `requirements.txt` and `requirements-lock.txt`, run the tests and `python -m src.evaluate`, and note the result in DECISIONS.md if the numbers move | High |

## Closed

| # | Type | Description | Priority | Closed |
|---|---|---|---|---|
| E01 | Enhancement | Treat impossible zeros (glucose, blood pressure, skinfold, insulin, BMI) as missing values [M1] | — | — |
| E02 | Enhancement | Leak-free pipelines: gap filling and rescaling are learned inside each training fold [M1] | — | — |
| E03 | Enhancement | Score every model on the same 50 cross-validation splits; report AUC, Brier score and sensitivity, not accuracy alone [M1] | — | — |
| E04 | Enhancement | "Lucky split" demonstration: the original recipe on 200 random splits [M1] | — | — |
| E05 | Enhancement | Screening cut-off, calibration check, glucose-rule benchmark, results by age band [M1] | — | — |
| E06 | Enhancement | In-browser risk explorer (model runs in JavaScript, no server) [M1] | — | — |
| E07 | Enhancement | Project page, lean notebook export, one-command build, parity tests [M1] | — | — |
| E08 | Enhancement | Compare missing-data strategies: median, missing flags, nearest neighbours, iterative, native, drop columns; test whether hidden readings can be guessed back [M2] | — | — |
| E09 | Enhancement | Multiple imputation: how much one person's risk moves because of guessed insulin (30 fills, 53 women change sides of the cut-off) [M2] | — | — |
| E10 | Enhancement | Splines, interactions (age by glucose) and log transforms; curves for glucose, BMI and age won (AUC 0.853 vs 0.838) [M3] | — | — |
| E11 | Enhancement | Explainable Boosting Machine (0.841) and monotonic-constraint boosting (0.832); neither beat the curves [M3] | — | — |
| E12 | Enhancement | Tuned SVM, k-NN, XGBoost, random forest, gradient boosting, neural network and curves in nested cross-validation (Optuna); none beat the published model [M4] | — | — |
| E13 | Enhancement | Formal model comparison (corrected resampled t-test); only k-NN clearly worse; curves vs straight lines downgraded to likely (p = 0.16) [M4] | — | — |
| E14 | Enhancement | Stacked ensemble of four model types; 0.849, no better than the curves model alone [M4] | — | — |
| E15 | Enhancement | Class weights vs SMOTE vs cut-off moving. Neither rebalancing trick beat moving the cut-off (same 152 to 154 false alarms to catch 85%), and both distort the risks [M5] | — | — |
| E16 | Enhancement | Decision-curve analysis and a cost-based cut-off: cut-off = 1 / (1 + cost ratio); the page offers 2x, 5x (default) and 10x [M5] | — | — |
| E17 | Enhancement | Permutation importance, partial-dependence and ICE curves, SHAP checked against the exact contributions, and a boosted-tree model ranked the same way; BMI plateau tested (shape real, benefit likely) [M6] | — | — |
| E18 | Enhancement | Counterfactual explanations in the app: the "What would change this?" box (smallest glucose or BMI drop that clears a flagged woman) [M6] | — | — |
| E19 | Enhancement | Bootstrap interval around each individual estimate, shown on the page, checked by a coverage simulation (covers 91% against the 95% label) [M7] | — | — |
| E20 | Enhancement | Conformal prediction with a "too uncertain to call" outcome, shown on the page at the 90% and 80% levels, guarantee verified on 300 splits [M7] | — | — |
| E21 | Enhancement | External validation on a different population: frozen model on 961 NHANES women (ranking holds, AUC 0.88; risks far too high) [M8] | — | — |
| E22 | Enhancement | Population-shift measurement (domain AUC 0.92), recalibration by one shift, subgroup checks by age and ethnic group [M8] | — | — |
| E23 | Enhancement | Clustering and low-dimensional maps (PCA, UMAP): one cloud, no stable groups; groups and distances do not improve AUC [M9] | — | — |
| E24 | Enhancement | Anomaly detection as a data-quality check (three methods, known extremes found); removing odd records changes nothing; page notice for unusual inputs [M9] | — | — |
| E25 | Enhancement | Model card (`docs/MODEL_CARD.md`), with a test that keeps its numbers in step with the metrics [M10] | — | — |
| E26 | Enhancement | GitHub Actions: tests and a full page build on every push; notebooks re-run on demand [M10] | — | — |
| E27 | Enhancement | Experiment tracking with MLflow: every evaluation run logged (settings, headline numbers, files, Git commit) [M10] | — | — |
| E28 | Enhancement | Optional Streamlit or FastAPI version on the VPS (Dropped: the static page already runs the model in the browser with no server (D34); can be revived if a live API is wanted) [M10] | — | — |
| E29 | Enhancement | Re-test insulin in a form that should matter: log scale and combined with glucose (insulin resistance), on women who have a reading; added nothing [M3] | — | — |
| E30 | Enhancement | Published model reduced to six inputs (insulin and skinfold left out); app, page numbers and tests follow the current model [M2] | — | — |
| E31 | Enhancement | Cut-offs set separately by age band (fix for B12). Tested; one shared cost-based cut-off does as well or better, so not adopted (not needed) [M5] | — | — |
| E32 | Enhancement | Published model switched to curves for glucose, BMI and age, with extremes held at the 1st and 99th percentiles; the app runs it from lookup tables [M3] | — | — |
| E33 | Enhancement | Documentation for non-analysts: a five-minute overview, a glossary, plain-language summaries on every finding and notebook, and a reworked project page (how it works, 100-women picture, findings told as a story with how to read each chart) [M3] | — | — |
| E34 | Enhancement | Presentation: a plan (PRESENTATION_PLAN.md), then a 12-slide deck for non-analysts in HTML, PowerPoint and PNG (plus PDF), linked from the project page; modelled on the meat-prices deck [M11] | — | 2026-11-29 |
| E35 | Enhancement | Disaster-recovery runbook (`DISASTER_RECOVERY.md`): what exists, where it is kept, how to rebuild the PC, the page and the VPS side from nothing; a test keeps it current; exact package versions saved in `requirements-lock.txt` [M11 (side task)] | — | — |
| B01 | Bug | Zeros were filled using statistics from the whole table before the train/test split (a leak). The insulin fill value (30.5) was the median of a column that was half zeros. [found M1] Status: Fixed by E01, E02 | — | — |
| B02 | Bug | "Training Score", "Mean Squared Error" and "R2" printed under every model were the logistic regression's numbers (`reg.score`, a stale `y_pred`), not that model's. [found M1] Status: Fixed: one scoring function for all models | — | — |
| B03 | Bug | The SVM grid search was fitted on all rows, test rows included (`grid_search.fit(X, y)`), then scored on those test rows. [found M1] Status: Fixed by E02 | — | — |
| B04 | Bug | Precision was described as "out of all the people in the dataset the model says 77% had diabetes". Precision is the share of flagged women who really have diabetes. [found M1] Status: Fixed in notebook text | — | — |
| B05 | Bug | The "About this Project" text was carried over from the life-expectancy project ("predict various life expectancies by country"). [found M1] Status: Fixed | — | — |
| B06 | Bug | DiabetesPedigreeFunction was described as a glucose test. It is a family-history score. [found M1] Status: Fixed | — | — |
| B07 | Bug | Exploratory notes said glucose, insulin, family history and pregnancies were lower among women with diabetes. All four are higher. [found M1] Status: Fixed, see notebook 01 section 1.5 | — | — |
| B08 | Bug | Text said 624 training rows. An 80/20 split of 768 gives 614 and 154. [found M1] Status: Fixed | — | — |
| B09 | Bug | Headline accuracies (79% to 81%) came from one favourable split; R2 and mean squared error were used to judge a yes/no classifier. [found M1] Status: Fixed by E03, E04 | — | — |
| B10 | Bug | One cut-off for everyone clears only 22% of healthy women aged 45 and over, so for that group the model flags nearly everyone. [found M1] Status: Fixed in part 2026-11-16 (E32): now 43%. The rest is the base rate (half of older women have diabetes) and weaker separation in that group | — | 2026-11-16 |
| B11 | Bug | The Git repo tracks eight old notebook copies (about 50 MB) and an unrelated `yield_df.csv`. [found M1] Status: Fixed 2026-11-15: moved to a local archive/ folder that Git ignores | — | 2026-11-15 |
| B12 | Bug | With one shared cut-off, the M3 curves model catches 60 of 84 cases under 30 (71%), against 67 (80%) for the M2 model. It gives young women lower, more accurate risks, so more fall under the cut-off. [found M3] Status: Fixed 2026-11-23 (M5): the cost-based cut-off of 0.17 catches 85% of cases under 30, with no age-specific rule | — | 2026-11-23 |
| E55 | Enhancement | Security.md written, with the Security checklist (version 3) filled in: 53 rows, dated checks, history scan and dependency audit [docs adoption] | Medium | 2026-12-24 |
| E56 | Enhancement | Site-Milestones.md created in the Desk's format, with Docs standard, Instructions and Security checklist lines [docs adoption] | Medium | 2026-12-24 |
| E57 | Enhancement | This task list converted to the Open/Closed format; every earlier ID kept [docs adoption] | Medium | 2026-12-24 |
| E58 | Enhancement | Beginning-End-Development-Guide.md written after the fact (overview, stack, decisions, steps, change log) [docs adoption] | Medium | 2026-12-24 |
| E59 | Enhancement | DISASTER_RECOVERY.md updated for instructions version 15: link to the shared recovery document, an Emergency plan (section 12), a restore-test record (section 13) [docs adoption] | Medium | 2026-12-24 |
| E65 | Enhancement | Technical-Design.md written from the template (version 4): architecture, data, interfaces, 14 business rules each with its test, quality, known gaps [docs adoption] | Medium | 2026-12-27 |
| E66 | Enhancement | Coding baseline files added: `.pre-commit-config.yaml`, `baseline/` (three scripts), the Ruff section in `pyproject.toml`, `requirements-dev.txt`; checked in a fresh clone (scripts pass Ruff, notebook check passes all 11 notebooks, 37 tests pass) [docs adoption] | Medium | 2026-12-27 |
| E67 | Enhancement | Letter "copy your Claude project's .md files": this Project's files list is empty, so nothing to copy; `docs/claude-project-files/_index.md` records that [docs adoption] | Low | 2026-12-27 |
| E60 | Enhancement | Owner: finish adopting the coding baseline on the PC: gitleaks installed, hooks installed (`pre-commit install`), run once over everything; formatting committed on its own (c24c09c, hooks skipped, see Development Guide 2026-12-30); `default_stages` fix in 09f2cdd [docs adoption] | High | 2026-12-30 |
| E36 | Enhancement | Project-Brief.md written after the fact (goals proposed, owner to confirm: E69) [docs adoption] | Medium | 2026-12-30 |
| E37 | Enhancement | Fallback-Guide.md written (kept out of the published docs list) [docs adoption] | Medium | 2026-12-30 |
| E38 | Enhancement | Training-Guide.md written, with the monthly, quarterly and yearly Upkeep lists [docs adoption] | Medium | 2026-12-30 |
| E39 | Enhancement | Learning-Guide.md written, with 22 rules for working on this project [docs adoption] | Medium | 2026-12-30 |
| E49 | Enhancement | Owner: GitHub settings checked and recorded: Dependabot alerts on, deploy keys and tokens checked, secret scanning on (S46 now Done). The 2 moderate alerts GitHub reported on 2026-12-30 are E72 | High | 2026-12-30 |

B01 to B09 were found in the original college notebook (`Diabetes.ipynb`) and are fixed in the rebuild. The original file is kept unchanged as the "before".

## How to use this file

- New idea: add the next E number to **Open** with a Type, a Priority and, if useful, the milestone.
- New problem: add the next B number to **Open** with where it was found.
- When an item is finished, move its row to **Closed** and fill the Closed date.
- Any TODO found in the code or the documents goes here, not only in the file where it was found.
