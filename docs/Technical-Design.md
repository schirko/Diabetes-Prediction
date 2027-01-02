# Technical Design: Diabetes Prediction (page title: Diabetes Risk Screening, Tested Honestly)

- **Last updated:** 2027-01-01
- **Matches code at:** ba7172f (the later commits change documents only)
- **Template version:** 5

## 1. Overview

A Python analysis of two public datasets (768 Pima women, 961 NHANES women) that evaluates a diabetes risk model honestly and publishes the result as a static page, 11 notebooks, a model card and a 12-slide deck. The published model is a logistic regression with curves for glucose, BMI and age; it is exported as lookup tables so the page can run it in the browser with no server. It runs on the owner's PC; the generated page is served by the Schirko site. This is a learning and portfolio project (see Beginning-End-Development-Guide.md section 1).

## 2. Architecture

```mermaid
flowchart LR
    data[data/diabetes.csv<br>data/nhanes_women.csv] --> src[src/ evaluation code]
    src --> rep[reports/ metrics.json, model.json, oof.csv ...]
    rep --> nb[notebooks 01-11]
    rep --> deck[deck/ build]
    rep --> site[src/build_site.py]
    nb --> site
    docs[docs/*.md] --> site
    deck --> site
    tpl[site_template/index.html] --> site
    site --> out[SITE_DIR: Schirko/scott/diabetes-prediction]
    src -. run history .-> mlf[(mlflow.db, PC only)]
```

How to read it: data go through `src/`, which writes every number into `reports/`. Everything published reads those files. What it means: a number can't be typed by hand without a test noticing.

| Part | What it does | Where it lives in the code | Runs on |
|---|---|---|---|
| Data loading and cleaning | Reads the CSVs, turns impossible zeros into missing values | `src/data.py` | PC |
| Models and pipelines | Leak-free pipelines, the published model, curves | `src/modeling.py`, `src/nonlinear.py`, `src/missing.py` | PC |
| Evaluation | Repeated cross-validation, thresholds, calibration; writes `reports/` | `src/evaluate.py`, `src/decision.py` | PC |
| Model contest | Tuned models in nested cross-validation | `src/contest.py` | PC |
| Explanations and uncertainty | Exact contributions, SHAP check, counterfactuals, bootstrap, conformal | `src/explain.py`, `src/uncertainty.py` | PC |
| External check and structure | NHANES validation, clustering, anomalies | `src/external.py`, `src/structure.py` | PC |
| Run tracking | Logs each evaluation to MLflow | `src/tracking.py` | PC |
| Notebooks | Narrate each milestone from the saved results | `notebooks/`, built by `tools/make_notebooks.py`, run by `src/run_notebooks.py` | PC (PyCharm) |
| Deck | Builds the 12-slide presentation (HTML, PDF, PowerPoint, PNG) | `deck/` | PC |
| Site builder | Fills the page template and docs, writes the site | `src/build_site.py`, `site_template/index.html` | PC, then served by the Schirko site |
| The page | Runs the model in the browser from lookup tables | `site_template/index.html` (one inline script) | Visitor's browser |

## 3. Data model

| Table or file | Key fields | Size | Holds personal data? | Where it lives | Backed up by |
|---|---|---|---|---|---|
| `data/diabetes.csv` | 8 measurements, `Outcome` | 768 rows | No (public, de-identified) | Git | Git |
| `data/nhanes_women.csv` | the same fields from NHANES | 961 rows | No (public, de-identified) | Git | Git |
| `data/nhanes/*.xpt` | raw CDC files | 7 files | No | PC only, git-ignored | Downloaded again (Disaster-Recovery.md section 4) |
| `reports/*` | metrics, model tables, out-of-fold predictions, contest and coverage results, maps | a few MB | No | Git | Git, or rebuilt by `python -m src.evaluate` |
| `mlflow.db`, `mlartifacts/` | run history | grows with use | No | PC only, git-ignored | Not backed up (stated in Disaster-Recovery.md section 1) |

## 4. Interfaces

| Interface | Kind | Sign-in needed | Purpose |
|---|---|---|---|
| `python -m src.evaluate` | command | no | Runs the whole evaluation; writes `reports/` and logs to MLflow |
| `python -m src.run_notebooks` | command | no | Re-runs every notebook top to bottom |
| `python -m src.build_site` | command | no | Builds the page into `SITE_DIR` (wipes and rebuilds it) |
| `python -m deck.build` | command | no | Builds the deck into `deck/dist/` |
| `python tools/freeze_lock.py` | command | no | Refreshes `requirements-lock.txt` |
| `mlflow ui --backend-store-uri sqlite:///mlflow.db` | command | no | Browse past runs on this PC |
| `https://schirko.com/scott/diabetes-prediction/` | page | no | The published page, notebooks, docs and deck |
| NHANES files (CDC) | outside data, downloaded by hand | no | Source of the external check |

No database server, API, account system or outside AI service.

## 5. Business rules

| ID | Rule | Where in code | Test that proves it |
|---|---|---|---|
| BR-1 | A zero in glucose, blood pressure, skinfold, insulin or BMI means "not measured" | `src/data.py:ZERO_MEANS_MISSING` | `test_zeros_become_missing` |
| BR-2 | Gap filling and rescaling are learned inside each training fold, never from the whole table | `src/modeling.py`, `src/missing.py` | `test_every_missing_data_strategy_runs_and_never_sees_a_gap` |
| BR-3 | The published model uses six inputs: insulin and skinfold are left out | `src/modeling.py:LEFT_OUT` | `test_current_model_leaves_out_insulin_and_skinfold` |
| BR-4 | The page's lookup-table model gives the same answers as scikit-learn | `src/evaluate.py` (export), `site_template/index.html` | `test_exported_model_matches_scikit_learn`, `test_curves_export_matches_scikit_learn` |
| BR-5 | Cut-off = 1 / (1 + cost ratio); ratios 2, 5, 10 with 5 as the default; the chosen cut-off is near the cheapest | `src/decision.py:COST_RATIOS` | `test_cost_based_cutoff_formula`, `test_cost_based_cutoff_is_near_the_cheapest` |
| BR-6 | The saved screening threshold catches at least 85% of cases (the Milestone 1 rule) | `src/evaluate.py:TARGET_SENSITIVITY` | `test_saved_threshold_meets_the_screening_target` |
| BR-7 | Counts add up: confusion counts, and the "per 100 women" picture | `src/evaluate.py`, `src/decision.py` | `test_confusion_counts_add_up`, `test_published_per_100_counts_add_up` |
| BR-8 | A woman's contributions add up exactly to her prediction; SHAP agrees | `src/explain.py` | `test_exact_contributions_add_up_to_the_prediction`, `test_shap_matches_the_exact_contributions` |
| BR-9 | The counterfactual is the smallest change that clears her | `src/explain.py` | `test_counterfactual_is_the_smallest_change_that_clears_her` |
| BR-10 | Conformal outcomes cover at about their stated level; the page's ranges come from the exported tables | `src/uncertainty.py` | `test_conformal_thresholds_on_a_toy_example`, `test_m7_coverage_is_near_its_targets`, `test_page_ranges_come_from_the_exported_tables` |
| BR-11 | Models are compared with the corrected resampled t-test | `src/contest.py` | `test_corrected_ttest` |
| BR-12 | The frozen model is checked on NHANES unchanged | `src/external.py` | `test_nhanes_table_and_frozen_model` |
| BR-13 | Structure and anomaly results match what the page's unusual-input notice uses | `src/structure.py` | `test_m9_structure_results_and_page_distance` |
| BR-14 | Every number on the model card, page, deck and milestone line comes from saved results | `src/build_site.py`, `deck/numbers.py` | `test_model_card_numbers_match_the_metrics`, `tests/test_deck.py`, `tests/test_portfolio_links.py`, `test_tracking_headline_has_the_numbers_worth_comparing` |

All 14 rules have a test.

## 6. Key design decisions

| Decision | Why, in one line | Decisions table row, or the project's decision log | Learning Guide (if any) |
|---|---|---|---|
| The model runs in the browser from lookup tables | No server to host or patch | Development Guide section 3 (D02, D34 in DECISIONS.md) | Learning-Guide.md section 4 |
| Notebooks are the source; shared code in `src/` | Saved outputs can't drift from code | Development Guide section 3 (D05) | Learning-Guide.md section 4 |
| Every number comes from `reports/` and is tested | Page, deck and docs can't disagree | Development Guide section 3 (D35, D37) | Learning-Guide.md section 4 |

## 7. Quality

- **Tests:** `python -m pytest -q` runs 37 tests (project 21, deck 6, DR document 6, portfolio links 4); all 37 pass in Claude's workspace on a fresh clone at 9f750fc plus the new documents (2026-12-24). On the owner's PC the full suite is run before each push.
- **Coding baseline** (Coding-Baseline.md, standard 3.20), state on 2026-12-30:

| Item | State |
|---|---|
| 1, 2. Pre-commit, gitleaks | Installed and run on the PC (E60 closed 2026-12-30): Ruff, gitleaks and the notebook check on commit, the tests on push. The formatting-only commit c24c09c and its push skipped the hooks once because old code still had findings (logged in the Development Guide). History scan for secrets done 2026-12-24 (Security.md S35) |
| 3. One Ruff rule set | `pyproject.toml`; the original `Diabetes.ipynb` is excluded; about 168 findings remain in old code (E61), fixed as files are touched; the three `baseline/` scripts are clean |
| 4. Pinned, checked dependencies | `requirements-lock.txt` pins all 185 packages and `pip-audit` was run 2026-12-24; `requirements.txt` stays loose (Desk feedback E63); tools in `requirements-dev.txt` |
| 5. A test for every business rule | Yes, section 5 |
| 6. Settings in one place | The one machine setting, `SITE_DIR`, is in `.env`; method constants sit in code beside their explanation (`src/decision.py`, `src/modeling.py`) |
| 7. Notebooks run top to bottom | The commit check passes all 11 notebooks (2026-12-27); the first code cell does not yet print where and when it ran (E71); the first monthly re-run is E62; no notebook is listed as unable to re-run yet |
| 8. Fixed, recorded seeds | `SEED = 42` in `src/modeling.py`, saved in `reports/metrics.json` |
| 9. Tests before every push | Pre-push hook active (2026-12-30); it passed on the last two pushes |
| 10. Numbers from saved results | Yes, BR-14 |

- **Performance and limits:** the full evaluation and all notebooks take several minutes on the owner's PC (not timed here); the site is about 16.7 MB in 52 files (build 2026-12-24).
- **Security:** see Security.md (checklist version 3).
- **Local models used:** none.

## 8. Known gaps and code review log

### Known gaps

- About 168 Ruff findings in old code (E61).
- Monthly routine not yet run or logged (E62).
- `requirements.txt` is not pinned (E63).
- Two moderate dependency alerts to review (E72); notebooks' first cell doesn't print where they ran (E71).
- The page's one inline script and style block the host's strict Content-Security-Policy (E45).

### Code reviews

| Date | Reviewer | Scope | Worth doing | Already fine | Wrong | Tasks created | Review |
|---|---|---|---|---|---|---|---|
| (none yet) | | | | | | | |
