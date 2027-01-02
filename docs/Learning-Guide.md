# Learning guide: understanding Diabetes Prediction

*Written after the fact (2026-12-30): records the project as it is, not as it was planned.* Plain language, for a new developer or a new Claude session who needs to carry on confidently. The reasons for each decision are in the Development Guide's Decisions table and in [DECISIONS.md](DECISIONS.md) (D01 to D37); this guide doesn't repeat them. For every technical term, see [GLOSSARY.md](GLOSSARY.md); for the five-minute version, [OVERVIEW.md](OVERVIEW.md).

## 1. What was built

The starting point was a college notebook on a well-known dataset (768 women of Pima heritage, 8 measurements each, and whether they developed diabetes within five years). It reported 81% accuracy. The project rebuilt it in eleven steps (milestones M1 to M11 in [MILESTONES.md](MILESTONES.md)) until the answer could be trusted, then published everything:

- **A model:** a logistic regression using six inputs (glucose, BMI, age and three others) with curves for glucose, BMI and age. It scores AUC 0.854.
- **A page** where anyone can move sliders and see the model's risk, a range around it, an explanation and a "this input is unusual" notice. The model runs in the visitor's browser from lookup tables; no server is involved.
- **Eleven notebooks** that tell the story in order: code, its result, how to read it, what it means.
- **A model card, a 12-slide deck, a findings list, a recovery runbook and 37 tests.**

It is a teaching and portfolio piece. It is not a medical tool, and the page says so.

## 2. What we found, in plain words

All figures are from the README and [FINDINGS.md](FINDINGS.md).

- **The old 81% was a lucky split.** The same method averages 77% over 200 different splits. One accuracy number from one split tells you very little.
- **A simple model held its own.** In a fair, tuned contest (nested cross-validation), nine rivals including XGBoost, a neural network and a stacked ensemble didn't beat the logistic regression with curves.
- **The cut-off should come from a stated cost, not a round number.** If a missed case counts as 5 false alarms, the cut-off is 0.17. Per 100 women it catches 33 of 35 cases with 30 false alarms. At the usual 0.50 it misses 39% of cases.
- **Rebalancing the data doesn't help.** Moving the cut-off does the same job without distorting the risks.
- **Glucose does most of the work.** Insulin and skinfold are about half missing and add nothing, so they are left out.
- **It works less well for women 45 and over.** Half of them have diabetes, so any model flags many of them. Part of the problem was the wrong curve shape, which was fixed.
- **On a different group of women it ranks well, but its risk numbers are far too high.** The 961 US women in the NHANES survey are ranked well by the frozen model, but the percentages don't carry over. That is why the page is a method demonstration, not a risk calculator.

## 3. How the pieces fit together

```mermaid
flowchart LR
  A[data] --> B[src/ code scores every model]
  B --> C[reports/ saved numbers]
  C --> D[notebooks, page, model card, deck]
  D --> E[src/build_site.py]
  E --> F[Schirko repo: scott/diabetes-prediction]
  F --> G[live page]
```

How to read it: the code writes every number into `reports/`; everything that is published reads those files. What it means: if you change the method, re-run the evaluation and the notebooks, rebuild, and the page, deck and documents follow. A number typed by hand somewhere would be caught by a test. The full design, with the business rules and the test that proves each, is in [Technical-Design.md](Technical-Design.md).

## 4. Why it is built this way

Short answers, with the decision numbers to look up:

- **In the browser, no server** (D02, D34): nothing to host, patch or keep alive, and it fits the static portfolio.
- **Notebooks are the source of truth** (D05): saved outputs can't drift from the code; shared logic lives in `src/` so notebooks stay short.
- **Every number comes from saved results and is tested** (D35, D37): the page, deck and documents can't disagree.
- **No medical claims** (D08): 768 women from one community in the 1980s show a method, not a diagnosis.
- **Accuracy is never reported alone** (D07): always answering "no diabetes" scores 65% and catches nobody.

## 5. What was learned

- Fair evaluation matters more than a fancier model: repeated splits, tuning inside the folds and a corrected significance test changed several early conclusions.
- Gaps in the data are a decision, not a chore: seven ways of filling them scored the same, so the two half-empty columns were dropped.
- A model can rank people well and still give wrong percentages on a new group. Check on outside data before trusting the numbers.
- Documenting every step, and making a test fail when a document goes stale, kept the project rebuildable by someone who wasn't there.

## 6. Where everything is

| What | Where |
|---|---|
| Start here, in plain English | `docs/OVERVIEW.md`, `docs/GLOSSARY.md` |
| What was established, by question | `docs/FINDINGS.md` |
| The plan, and why each choice | `docs/MILESTONES.md`, `docs/DECISIONS.md` |
| The record of every step and change | `docs/Beginning-End-Development-Guide.md` |
| Tasks and bugs (the one list) | `docs/ENHANCEMENTS_AND_BUGS.md` |
| Milestones for the Desk | `docs/Site-Milestones.md` |
| How the code is built | `docs/Technical-Design.md` |
| What this is for | `docs/Project-Brief.md` |
| Set it up from nothing, or run it | `docs/Fallback-Guide.md`, `docs/Training-Guide.md` |
| Rebuilding outside the PC | `docs/DISASTER_RECOVERY.md` |
| Security checks | `docs/Security.md` |
| The model on one page | `docs/MODEL_CARD.md` |
| Unlisted extra files | `docs/PRESENTATION_PLAN.md` (the deck's plan), `docs/claude-project-files/_index.md` (a record that the Claude project held no files) |

## 7. Rules for working on this project

One line each, with why. This is the one place these rules live.

1. **The folder on the owner's PC is the master.** Anything in the Claude project's files or an artifact is a copy; if they disagree, the local files win and the owner is told.
2. **Never edit generated files by hand** (the site in `SITE_DIR`, `deck/dist/`, `reports/`, the notebooks' outputs). They are rebuilt, and a hand edit is lost or makes a test fail.
3. **`python -m src.build_site` wipes `SITE_DIR` first.** Don't keep anything else in that folder.
4. **Never edit `scott/index.html` or `backbar.css` in the Schirko repo.** The portfolio project owns them; a change to this project's card is written as text and handed over.
5. **Never open or print the Schirko `.env`.** It isn't this project's; this project's own `.env` holds only a folder path.
6. **No number is typed by hand** in the page, deck, model card or documents. It comes from `reports/` and a test checks it, so a stale number fails instead of misleading.
7. **Randomness is fixed: seed 42.** Same code and package versions give the same results; change a seed only with a note in `DECISIONS.md`.
8. **Don't change the published model or its cut-off without a new D number**, a re-run of `python -m src.evaluate`, a look at `git diff reports/metrics.json` and a refreshed lock file. The published numbers are quoted in many places.
9. **Never describe it as a medical tool.** It is a method demonstration on a small, old, single-community dataset.
10. **Don't commit** `.env`, `data/nhanes/`, `mlflow.db`, `mlartifacts/`, `archive/` or `notes/`. They are private, big or disposable; `.gitignore` lists them.
11. **A new command, package, ignored file, setting or outside data file updates `DISASTER_RECOVERY.md` in the same commit.** A test fails if it doesn't.
12. **Keep Security.md, Fallback-Guide.md, Training-Guide.md, Learning-Guide.md, Project-Brief.md and Technical-Design.md out of the published list** (`DOCS` in `src/build_site.py`). The site folder is public and these name the project's internals. Open weaknesses are never described in detail anywhere.
13. **`Diabetes.ipynb` stays unchanged.** It is the original college notebook, the "before". The Ruff and pre-commit checks skip it on purpose.
14. **Documents say "the owner", never a person's name.** The portfolio at `schirko.com/scott` may show the owner's name and photo, never his personal email. Names inside paths, addresses and account names stay as they are.
15. **Old code is brought up to the coding baseline only when it is touched** (E61), never in a big rewrite. New and changed code meets it.
16. **Run the tests after each change and the full suite before each push.** The push hook runs them; the commit hook runs Ruff, gitleaks and the notebook check. Skip the hooks only with a stated reason, logged in the Development Guide.
17. **The owner runs git.** After changes, give him the commands in one or two blocks that start with `cd` and the environment activation. Commit messages end with the Co-Authored-By and Claude-Session lines.
18. **Helpers are welcome** for side-by-side work (searching, reading, checking, running a local model over many items). Decisions, hard-to-undo changes and anything that reaches outside this PC stay with the chat and the owner.
19. **Notebooks are run in PyCharm**, or from the terminal with `nbconvert` for long runs. Give PyCharm steps unless a terminal run is needed.
20. **Explain results in plain language:** how to read it, what it means, what we were looking for, and what's next.
21. **The page title is one constant,** `PROJECT_NAME` in `src/build_site.py`. The folder, repository, address and Desk project name keep the original "Diabetes Prediction".
22. **Python 3.14 on the PC, 3.12 in GitHub Actions.** Anything that works only on one is a bug to report, not hide.

## 8. Known fragile spots

- MLflow's older file-based store is no longer supported; the project uses SQLite (`mlflow.db`).
- `umap-learn` draws the same map only for the same package version.
- The boosted-tree importance shares and the pairwise Explainable Boosting Machine scores can move in the last decimals between environments (DISASTER_RECOVERY.md section 7).
- Ruff still reports findings in old code (E61); the commit check looks only at the files in the commit.
- The page's one inline script and style block a strict host Content-Security-Policy (E45).
