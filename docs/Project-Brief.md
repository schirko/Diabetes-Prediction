# Project brief: Diabetes Prediction

*Written after the fact (2026-12-30): records the project as it is, not as it was planned.* The plan that was written before the work is in [MILESTONES.md](MILESTONES.md); this brief links to it instead of copying it. Where something wasn't written down at the time, this brief says "Not recorded".

- Project kind: Project (learning and portfolio), not a business. No brand, no customers, no revenue.
- Page title on the portfolio: "Diabetes Risk Screening, Tested Honestly". The folder, repository and address keep the original name, Diabetes Prediction.

## 1. Purpose

A well-known college exercise (predict diabetes from 768 women's measurements) usually ends with one accuracy number from one lucky split. This project does the same exercise the honest way and shows its work: a fair evaluation, missing data handled without leaks, a tuned contest between models, explanations, uncertainty, a check on a different group of women, a model card, and a page where anyone can try the model.

It exists to learn the whole workflow properly and to show it to employers. It is a teaching and portfolio piece, not a medical tool, and says so on the page and the model card (D08 in [DECISIONS.md](DECISIONS.md)).

## 2. Audience

| Who | What they need | How they find it |
|---|---|---|
| An employer or hiring reviewer | Proof the owner can plan, test, explain and document data-science work end to end | The card on the owner's employer portfolio (`schirko.com/scott`), then the project page, the 12-slide deck and the GitHub repository |
| A data-science learner | A worked example of honest evaluation, with every term explained | The README, `docs/OVERVIEW.md` and `docs/GLOSSARY.md` |
| The owner | A reference for how each technique was done and why | The notebooks, `docs/FINDINGS.md` and `docs/DECISIONS.md` |

Not an audience: patients or clinicians. The page tells them so.

## 3. Goals and how we'll measure them

The project has no launch date. The measures below count from 2026-12-30, the day this brief was written. They were set after the fact and are proposals until the owner confirms them (see E69).

| Goal | Measure | 3 months | 6 months | 12 months |
|---|---|---|---|---|
| The work stays correct and reproducible | Tests pass, notebooks re-run, `pip-audit` clean or explained; logged each month in the Development Guide | Three monthly routines logged | Six logged | Twelve logged, and one fresh-clone restore test done (E48) |
| The page stays live and honest | The live page, task list and notebook pages answer 200 and the numbers on them match `reports/` | Checked at each monthly routine | Same | Same |
| It helps the owner get work | The owner says whether the page, deck or repository came up in an application or interview | Owner reports | Owner reports | Review: keep, extend or retire |

"Not yet measured" is the honest status for every row at this date. The page itself collects no analytics, so page views are not a measure.

## 4. Competitors and alternatives

Not recorded: no competitor research was kept. The alternatives, named generally:

- **The same dataset, done the usual way:** public notebooks that report accuracy on one random split. This project's difference is the evaluation (50 repeated splits, nested tuning, leak-free pipelines, an outside check) and the documentation of every decision.
- **Published diabetes risk tools** (questionnaires and clinical scores from health bodies): they are built and validated for real use. This project does not compete with them; it is a method demonstration on a small public dataset.
- **The original college notebook** (`Diabetes.ipynb`, kept unchanged): the "before" the project is measured against. It reported 81% accuracy; the same method averages 77% over 200 splits.

## 5. Scope

**In (all done, see [MILESTONES.md](MILESTONES.md) M1 to M11):**
- an honest baseline, the missing-data study, curved effects, a tuned model contest, cost-based cut-offs, explanations, uncertainty, an outside check on 961 NHANES women, maps of the data, a model card, tests, automatic checks, run tracking, a recovery runbook and a 12-slide deck;
- one static project page that runs the published model in the browser, plus the notebooks and documents it links to.

**Out (named so they don't creep back in):**
- any medical use, diagnosis or advice;
- a server or API version (E28 dropped, D34): the page needs no back end;
- collecting visitors' measurements or any personal data;
- user accounts, payments, email, a database server or an outside AI service;
- retraining or recalibrating the published model on new data after Milestone 8 (D27);
- rebalancing the data and per-age cut-offs (rejected with evidence, D18 and D19).

## 6. Constraints

- **Budget:** free. No paid services; the page rides on the existing Schirko site (OVHcloud VPS, Coolify), recovered once for every site in IntelliDec Desk's shared recovery document.
- **Privacy:** only public, de-identified datasets (NIDDK Pima data; NHANES 2013 to 2014 from the CDC). The page sends nothing anywhere; its one outside call is the page's two Google Fonts (E44 to self-host them).
- **Publishing:** the page lives in the Schirko repository under `scott/diabetes-prediction/`, with `noindex` and the portfolio's back bar. The repository is public by the owner's choice.
- **Names:** the owner's name appears only on the employer portfolio pages; this project's documents say "the owner".
- **Machine:** built and run on the owner's PC (Python 3.14, no GPU needed); GitHub Actions uses Python 3.12.

## 7. Assumptions and dependencies

- The CDC keeps the NHANES 2013 to 2014 files at the same address (only needed to rebuild `data/nhanes_women.csv`; the small table is committed).
- The Schirko site and its VPS stay up; the project's page is served from them. The Schirko project owns `scott/index.html` and `backbar.css`; this project hands over wording for its card as text.
- Owner: confirms the goals in section 3 (E69).
- Owner: runs git and pushes both repositories himself.

## 8. Brand

None. The project is shown on the owner's employer portfolio at `schirko.com/scott`, which is the one place his name and photo may appear (never his personal email). It does not sit under an IntelliDec business and is not for sale. If it ever becomes a business, the standard's business documents are added then and the change recorded in the Development Guide.
