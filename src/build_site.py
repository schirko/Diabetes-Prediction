"""Build the static project site.

    python -m src.build_site

Reads reports/ (run `python -m src.evaluate` first) and the executed notebooks,
and writes a self-contained site into SITE_DIR. Set SITE_DIR in a .env file at
the project root (see .env.example); without it the site goes to ./site.

Everything in the output folder is generated. Never edit it by hand: change
site_template/index.html, the notebooks or docs/*.md and rebuild.
"""

import datetime as dt
import html
import json
import math
import os
import re
import shutil

import markdown
import nbformat
import pandas as pd
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

from . import figures
from .data import LABELS, ROOT

PROJECT_NAME = "Diabetes Risk Screening, Tested Honestly"
SLUG = "diabetes-prediction"
REPO_URL = "https://github.com/schirko/Diabetes-Prediction"
REPORTS = ROOT / "reports"

NOTEBOOK_BLURBS = {
    "01_data_audit": 'What is really in the table: the zeros that mean "not measured", how common diabetes is, '
    "and which measurements differ between the two groups.",
    "02_honest_evaluation": "Why the original 81% can't be trusted, a leak-free pipeline, and six models compared "
    "on the same 50 splits.",
    "03_thresholds_and_calibration": "Choosing a cut-off for screening, checking the probabilities, results by age, "
    "and the eight-input baseline model.",
    "04_missing_data": "Seven ways to handle the missing readings, a test of whether insulin can be guessed back, "
    "and why the published model now leaves insulin and skinfold out.",
    "11_unsupervised_structure": "Maps of the women, a search for natural groups (there are none that hold up), a check of the "
    "odd records, and a notice for women who look unlike the ones the model learned from.",
    "10_external_validation": "The finished model, unchanged, tested on 961 women from a US national health survey: the ranking "
    "holds up, the risk numbers do not, and what that means for the cut-offs and for different groups of women.",
    "09_uncertainty": "A 95% range around each woman's risk, a simulation of whether that range is honest, and a "
    "conformal rule that says yes, no or too uncertain to call, with its guarantee checked.",
    "08_explainability": "Which inputs matter, what shape each curve has, whether the BMI plateau is real, a SHAP check "
    "against the model's exact contributions, and what change would clear a flagged woman.",
    "05_curved_effects": "Why the model over-flagged older women, nine curved and boosted models compared, "
    "insulin's second hearing, and the curved model the page now runs.",
    "07_decisions_and_costs": "Does rebalancing the data help, what a missed case costs, where the cut-off should go, and "
    "whether age groups need their own.",
    "06_model_contest": "Nine model types tuned fairly with nested cross-validation, a corrected test of the "
    "differences, a stacked ensemble, and why the page keeps its model.",
}
DOCS = [
    "OVERVIEW",
    "GLOSSARY",
    "FINDINGS",
    "MILESTONES",
    "ENHANCEMENTS_AND_BUGS",
    "DECISIONS",
    "MODEL_CARD",
    "DISASTER_RECOVERY",
]

PAGE_CSS = """
:root { --bg:#f6f5f1; --surface:#fff; --ink:#1c211e; --muted:#4a524d; --line:#e2e0d8; --accent:#2E6A4C; --code:#f3f2ec; }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--ink); font:16.5px/1.6 Inter,system-ui,sans-serif; }
.wrap { max-width:900px; margin:0 auto; padding:8px 20px 60px; }
h1,h2,h3 { font-family:"Space Grotesk",Inter,system-ui,sans-serif; line-height:1.2; }
h1 { font-size:34px; margin:32px 0 12px; } h2 { font-size:24px; margin:44px 0 8px; } h3 { font-size:18px; }
a { color:var(--accent); }
pre { background:var(--code); border:1px solid var(--line); border-radius:10px; padding:12px 14px; overflow-x:auto;
      font:13.5px/1.5 ui-monospace,Consolas,monospace; margin:10px 0; }
code { font:0.92em ui-monospace,Consolas,monospace; background:var(--code); padding:1px 4px; border-radius:4px; }
pre code { background:none; padding:0; }
.out { background:var(--surface); border:1px solid var(--line); border-left:4px solid var(--accent); }
.out-table { overflow-x:auto; margin:10px 0; }
table { border-collapse:collapse; background:var(--surface); font-size:14px; }
th,td { border:1px solid var(--line); padding:6px 11px; text-align:left; vertical-align:top; }
.out-table td { text-align:right; font-variant-numeric:tabular-nums; }
th { background:#f1f0eb; }
img { max-width:100%; height:auto; border:1px solid var(--line); border-radius:10px; background:#fff; margin:8px 0; }
blockquote { margin:16px 0; padding:12px 18px; background:var(--surface); border:1px solid var(--line);
             border-left:4px solid var(--accent); border-radius:10px; }
blockquote p { margin:0; }
.lbl { font-size:11.5px; letter-spacing:.08em; text-transform:uppercase; color:var(--muted); font-weight:600; margin:16px 0 -4px; }
footer { margin-top:48px; padding-top:16px; border-top:1px solid var(--line); color:var(--muted); font-size:14px; }
"""


def site_dir():
    """SITE_DIR from the environment or the .env file, else ./site."""
    env = ROOT / ".env"
    if "SITE_DIR" not in os.environ and env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("SITE_DIR="):
                os.environ["SITE_DIR"] = line.split("=", 1)[1].strip().strip('"')
    from pathlib import Path

    return Path(os.environ.get("SITE_DIR", ROOT / "site"))


def backbar() -> str:
    """The portfolio's shared back bar. Markup only; the portfolio owns the stylesheet."""
    return f"""<div class="sx-backbar">
  <a class="sx-back" href="/scott/">
    <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5"/><path d="m12 19-7-7 7-7"/></svg>
    Portfolio
  </a>
  <span class="sx-crumb">{PROJECT_NAME}</span>
  <span class="sx-links"><a href="/scott/{SLUG}/">Project page</a><a href="/scott/{SLUG}/docs/OVERVIEW.html">Start here</a><a href="/scott/{SLUG}/docs/FINDINGS.html">Findings</a><a href="/scott/{SLUG}/docs/GLOSSARY.html">Glossary</a></span>
</div>"""


def shell(title: str, body: str) -> str:
    """Wrap a sub-page (notebook or doc) in the shared page frame."""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{html.escape(title)} · {PROJECT_NAME}</title>
<link rel="stylesheet" href="/scott/backbar.css">
<link rel="icon" href="/scott/favicon.ico" sizes="32x32">
<link rel="icon" type="image/png" sizes="16x16" href="/scott/favicon-16.png">
<link rel="icon" type="image/png" sizes="32x32" href="/scott/favicon-32.png">
<link rel="apple-touch-icon" href="/scott/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>{PAGE_CSS}{HtmlFormatter(style="friendly").get_style_defs(".hl")}</style></head>
<body>{backbar()}<div class="wrap">
{body}
<footer><a href="/scott/{SLUG}/">{PROJECT_NAME}</a> · built {dt.date.today():%B %d, %Y}</footer>
</div></body></html>"""


def md(text: str) -> str:
    return markdown.markdown(text, extensions=["tables", "fenced_code"])


def render_notebook(path) -> tuple:
    """Turn an executed notebook into a small HTML page. Returns (title, html)."""
    nb = nbformat.read(path, as_version=4)
    parts, title = [], path.stem
    fmt = HtmlFormatter(cssclass="hl", nowrap=False)
    for cell in nb.cells:
        if cell.cell_type == "markdown":
            m = re.match(r"#\s+(.+)", cell.source)
            if m and title == path.stem:
                title = m.group(1).strip()
            parts.append(md(re.sub(r"\]\(\.\./docs/(\w+)\.md\)", r"](../docs/\1.html)", cell.source)))
            continue
        parts.append('<div class="lbl">Code</div>' + highlight(cell.source, PythonLexer(), fmt))
        outs = []
        for o in cell.get("outputs", []):
            data = o.get("data", {})
            if o.output_type == "stream":
                outs.append(f'<pre class="out">{html.escape(o.text)}</pre>')
            elif "image/png" in data:
                outs.append(
                    f'<img alt="Chart produced by the code above" src="data:image/png;base64,{data["image/png"]}">'
                )
            elif "text/html" in data:
                table = re.sub(r"<style.*?</style>", "", data["text/html"], flags=re.S)
                outs.append(f'<div class="out-table">{table}</div>')
            elif "text/plain" in data:
                outs.append(f'<pre class="out">{html.escape(data["text/plain"])}</pre>')
        if outs:
            parts.append('<div class="lbl">Result</div>' + "".join(outs))
    return title, shell(title, "\n".join(parts))


def pct(v, digits=0):
    return f"{v * 100:.{digits}f}%"


def tokens(m: dict) -> dict:
    """Every number on the front page, formatted, straight from metrics.json."""
    cur, m2 = m["current"], m["m2"]  # headline numbers describe the current (published) model
    comp, ls, scr, dft = m["comparison"], m["lucky_split"], cur["threshold_screening"], cur["threshold_default"]
    old = next(b for b in cur["by_age"] if b["band"].startswith("45"))
    logistic_aucs = [v["auc"] for k, v in m2["strategies"].items() if not k.startswith("Gradient")]
    best_recovery = max(v["r2"] for v in m2["recovery"]["Insulin"].values())
    b10 = m["m3"]["b10"]
    young = next(b for b in cur["by_age"] if b["band"].startswith("21"))
    m5 = m["m5"]
    pub = m5["published"]  # the published cut-off now comes from a stated cost (M5), not the 85% rule
    tp, fn, fp, tn = per_100([pub["counts"]["tp"], pub["counts"]["fn"], pub["counts"]["fp"], pub["counts"]["tn"]])
    _, fn_d, fp_d, _ = per_100([dft["tp"], dft["fn"], dft["fp"], dft["tn"]])
    p100 = {
        "p100_tp": tp,
        "p100_fn": fn,
        "p100_fp": fp,
        "p100_tn": tn,
        "p100_pos": tp + fn,
        "p100_neg": fp + tn,
        "p100_fn_def": fn_d,
        "p100_fp_def": fp_d,
    }
    ratio_rows = {}
    for r, v in m5["costs"]["ratios"].items():
        ctp, cfn, cfp, ctn = per_100([v["counts"]["tp"], v["counts"]["fn"], v["counts"]["fp"], v["counts"]["tn"]])
        ratio_rows |= {
            f"r{r}_cut": f"{v['cutoff']:.2f}",
            f"r{r}_tp": str(ctp),
            f"r{r}_fn": str(cfn),
            f"r{r}_fp": str(cfp),
            f"r{r}_tn": str(ctn),
            f"r{r}_flag": str(ctp + cfp),
            f"r{r}_cost": f"{v['cost_per_100']['Cost-based cut-off']:.0f}",
            f"r{r}_young": pct(m5["bands"]["by_ratio"][r]["at_cost_cutoff"][0]["sensitivity"]),
        }
    reb, c5 = m5["rebalancing"], m5["costs"]["ratios"]["5"]
    pol5 = m5["bands"]["by_ratio"]["5"]["policies"]
    m6 = m["m6"]
    perm, bp, sh, cf5 = m6["permutation"], m6["bmi_plateau"], m6["shap"], m6["counterfactual"]["5"]
    cf_rows = {}
    for r, v in m6["counterfactual"].items():
        cf_rows |= {
            f"cf{r}_either": pct(v["either"]),
            f"cf{r}_glucose": pct(v["glucose_alone"]),
            f"cf{r}_bmi": pct(v["bmi_alone"]),
            f"cf{r}_flagged": str(v["flagged"]),
        }
    m6_tokens = cf_rows | {
        "perm_glucose": f"{perm['Glucose']['mean']:.2f}",
        "perm_bmi": f"{perm['BMI']['mean']:.2f}",
        "perm_age": f"{perm['Age']['mean']:.2f}",
        "shap_diff": f"{sh['max_abs_difference']:.3f}",
        "shap_share_glucose": pct(sh["share"]["Glucose"]),
        "boost_rho": f"{m6['boosted']['spearman']:.1f}",
        "bmi_up_24_30": f"{bp['odds']['24_to_30']:.1f}",
        "bmi_up_30_42": f"{bp['odds']['30_to_42']:.1f}",
        "bmi_low_30_42": f"{math.exp(bp['interval']['plateau'][0]):.1f}",
        "bmi_high_30_42": f"{math.exp(bp['interval']['plateau'][1]):.1f}",
        "bmi_steady": f"{math.exp(bp['steady_rise_if_not_flat']):.0f}",
        "bmi_p": f"{bp['curve_vs_straight_bmi']['p']:.2f}",
        "bmi_dauc": f"{bp['curve_vs_straight_bmi']['diff']:.3f}",
        "cf_glu_median": f"{cf5['median_glucose_drop']:.0f}",
        "cf_bmi_median": f"{cf5['median_bmi_drop']:.1f}",
        "cf_below30": pct(cf5["cleared_by_either_when_risk_below_30"]),
        "cf_risk_median": pct(cf5["flagged_risk_median"]),
        "cf_flag_per100": str(round(cf5["share_flagged"] * 100)),
        "cf_glu_lim": f"{cf5['limits']['Glucose']:.0f}",
        "cf_bmi_lim": f"{cf5['limits']['BMI_share'] * 100:.0f}",
    }
    m7 = m["m7"]
    iv, cv, conf, sp = m7["intervals"], m7["coverage"], m7["conformal"], m7["spread_check"]
    m7_tokens = {
        "iv_median": pct(iv["median_width"]),
        "iv_low": pct(iv["by_risk"]["under 10%"]["median_width"]),
        "iv_mid": pct(iv["by_risk"]["30% to 60%"]["median_width"]),
        "iv_p90": pct(iv["p90_width"]),
        "iv_cut_inside": pct(iv["cutoff_inside"]["5"]["share"]),
        "cov_boot": pct(cv["coverage_mean"]),
        "cov_boot_low": pct(cv["coverage_low"]),
        "cov_boot_high": pct(cv["coverage_high"]),
        "spread_ratio": f"{sp['median_ratio']:.1f}",
        "spread_corr": f"{sp['corr_log_sd']:.2f}",
        "cf90_cov0": pct(conf["0.1"]["cov0"]),
        "cf90_cov1": pct(conf["0.1"]["cov1"]),
        "cf80_cov0": pct(conf["0.2"]["cov0"]),
        "cf80_cov1": pct(conf["0.2"]["cov1"]),
        "cf90_unc": pct(conf["0.1"]["uncertain"]),
        "cf80_unc": pct(conf["0.2"]["uncertain"]),
        "cf90_no": pct(conf["0.1"]["no"]),
        "cf90_yes": pct(conf["0.1"]["yes"]),
        "cf80_no": pct(conf["0.2"]["no"]),
        "cf80_yes": pct(conf["0.2"]["yes"]),
        "cf90_nowrong": pct(conf["0.1"]["no_wrong"]),
        "cf90_yeswrong": pct(conf["0.1"]["yes_wrong"]),
        "cf80_nowrong": pct(conf["0.2"]["no_wrong"]),
        "cf80_yeswrong": pct(conf["0.2"]["yes_wrong"]),
        "cf90_low": pct(m7["page_thresholds"]["0.1"]["low"]),
        "cf90_high": pct(m7["page_thresholds"]["0.1"]["high"]),
        "cf80_low": pct(m7["page_thresholds"]["0.2"]["low"]),
        "cf80_high": pct(m7["page_thresholds"]["0.2"]["high"]),
    }
    m8 = m["m8"]
    x5 = m8["cutoffs"]["5"]
    m8_tokens = {
        "x_n": f"{m8['n']:,}",
        "x_pos": str(m8["positives"]),
        "x_prev": pct(m8["prevalence"], 1),
        "x_prev_pima": pct(m8["pima_prevalence"]),
        "x_auc": f"{m8['auc']['value']:.2f}",
        "x_auc_lo": f"{m8['auc']['low']:.2f}",
        "x_auc_hi": f"{m8['auc']['high']:.2f}",
        "x_auc_glu": f"{m8['glucose_only']['auc']:.2f}",
        "x_pred": pct(m8["calibration"]["mean_predicted"]),
        "x_top_pred": pct(m8["bands"]["60% and over"]["mean_predicted"]),
        "x_top_obs": pct(m8["bands"]["60% and over"]["observed"]),
        "x_flag5": pct(x5["flagged"]),
        "x_flag5_pima": pct(m8["cutoffs_pima"]["5"]["flagged"]),
        "x_sens5": pct(x5["sensitivity"]),
        "x_fa5": f"{x5['false_alarms_per_100']:.0f}",
        "x_prec5": pct(x5["precision"], 1),
        "x_domain": f"{m8['domain_auc']:.2f}",
        "x_age_nh": f"{m8['shift']['Age']['nhanes_median']:.0f}",
        "x_age_pima": f"{m8['shift']['Age']['pima_median']:.0f}",
        "x_brier": f"{m8['calibration']['brier']:.3f}",
        "x_brier_avg": f"{m8['calibration']['brier_prevalence_only']:.3f}",
        "x_brier_recal": f"{m8['recalibrated']['brier']:.3f}",
    }
    m9 = m["m9"]
    ft, rc, er = m9["feature_test"], m9["reach"], m9["error_check"]["isolation"]
    m9_tokens = {
        "y_pc2": pct(sum(m9["pca"]["explained"][:2])),
        "y_sil2": f"{m9['scan']['2']['silhouette']:.2f}",
        "y_null2": f"{m9['scan']['2']['null_mean']:.2f}",
        "y_stab_max": f"{max(v['stability'] for v in m9['scan'].values()):.2f}",
        "y_auc_base": f"{ft['base_auc']:.3f}",
        "y_auc_member": f"{ft['member']['auc']:.3f}",
        "y_auc_dist": f"{ft['distance']['auc']:.3f}",
        "y_auc_odd": f"{ft['anomaly']['auc']:.3f}",
        "y_trim_diff": f"{m9['trim_test']['diff']:+.4f}",
        "y_removed": str(m9["n_removed"]),
        "y_ins_rank": f"{m9['eight_inputs']['insulin_846']['rank_of_768']:.0f}",
        "y_skin_rank": f"{m9['eight_inputs']['skinfold_99']['rank_of_768']:.0f}",
        "y_bmi_rank": f"{m9['eight_inputs']['bmi_67']['rank_of_768']:.0f}",
        "y_nh_out": pct(rc["nhanes_over_q95"]),
        "y_nh_out99": pct(rc["nhanes_over_q99"]),
        "y_w_odd": f"{rc['pima_over_q95_width'] * 100:.0f}",
        "y_w_rest": f"{rc['pima_rest_width'] * 100:.0f}",
        "y_obs_flag": pct(rc["flagged"]["observed"]),
        "y_obs_typ": pct(rc["typical"]["observed"]),
    }
    extra = (
        ratio_rows
        | m6_tokens
        | m7_tokens
        | m8_tokens
        | m9_tokens
        | {
            "pub_ratio": str(pub["ratio"]),
            "cut85": f"{scr['threshold']:.2f}",
            "cut85_pct": pct(scr["threshold"]),
            "old_ratio": f"{m5['costs']['old_implied_ratio']:.1f}",
            "cost5_old": f"{c5['cost_per_100']['Old rule (catch 85%)']:.0f}",
            "cost5_all": f"{c5['cost_per_100']['Test everybody']:.0f}",
            "cost5_glu": f"{c5['cost_per_100']['Glucose of 140 or more']:.0f}",
            "cost5_none": f"{c5['cost_per_100']['Test nobody']:.0f}",
            "fa_pub": f"{reb['Published model']['false_alarms_for_85']:.0f}",
            "fa_cw": f"{reb['Class weights']['false_alarms_for_85']:.0f}",
            "fa_smote": f"{reb['SMOTE']['false_alarms_for_85']:.0f}",
            "risk_cw": pct(reb["Class weights"]["mean_risk"]),
            "risk_smote": pct(reb["SMOTE"]["mean_risk"]),
            "risk_pub": pct(reb["Published model"]["mean_risk"]),
            "band_single": f"{pol5['Single cost-based cut-off']['cost_per_100']:.0f}",
            "band_each": f"{pol5['Cheapest per band']['cost_per_100']:.0f}",
            "slope_45": f"{m5['bands']['calibration'][2]['slope']:.2f}",
            "slope_30": f"{m5['bands']['calibration'][0]['slope']:.2f}",
        }
    )
    return (
        {k: str(v) for k, v in p100.items()}
        | extra
        | {
            "project_name": PROJECT_NAME,
            "slug": SLUG,
            "repo_url": REPO_URL,
            "built": f"{dt.date.today():%B %d, %Y}",
            "lucky_mean": pct(ls["mean"]),
            "lucky_min": pct(ls["min"]),
            "lucky_max": pct(ls["max"]),
            "lucky_beat": pct(ls["share_below_original"]),
            "auc": f"{cur['oof_auc']:.2f}",
            "auc_lo": f"{cur['oof_auc_ci'][0]:.2f}",
            "auc_hi": f"{cur['oof_auc_ci'][1]:.2f}",
            "n_inputs": str(len(cur["features"])),
            "strat_lo": f"{min(logistic_aucs):.3f}",
            "strat_hi": f"{max(logistic_aucs):.3f}",
            "rec_insulin": pct(best_recovery),
            "flips": str(m2["spread"]["flips_total"]),
            "flips_pct": pct(m2["spread"]["flips_total"] / m["n"]),
            "sens_default": pct(dft["sensitivity"]),
            "sens_screen": pct(scr["sensitivity"]),
            "miss_default": pct(1 - dft["sensitivity"]),
            "cut": f"{pub['cutoff']:.2f}",
            "fn_default": str(dft["fn"]),
            "fp_default": str(dft["fp"]),
            "fp_screen": str(scr["fp"]),
            "insulin_missing": pct(m["missing"]["Insulin"] / m["n"]),
            "insulin_n": str(m["missing"]["Insulin"]),
            "skin_n": str(m["missing"]["SkinThickness"]),
            "auc_lr": f"{comp['Logistic regression']['auc']:.3f}",
            "auc_rf": f"{comp['Random forest']['auc']:.3f}",
            "auc_gb": f"{comp['Gradient boosting']['auc']:.3f}",
            "auc_dt": f"{comp['Decision tree']['auc']:.3f}",
            "auc_glu": f"{comp['Glucose only (logistic)']['auc']:.3f}",
            "cal_slope": f"{cur['calibration']['slope']:.2f}",
            "spec_old": pct(old["specificity"]),
            "fp_m2": str(b10["straight"]["all"]["fp"]),
            "spec_old_m2": pct(b10["straight"]["age_45plus"]["specificity"]),
            "auc_old": f"{old['auc']:.2f}",
            "auc_young": f"{young['auc']:.2f}",
            "sens_young": pct(b10["curves"]["under_30"]["sensitivity"]),
            "cut_pct": pct(pub["cutoff"]),
            "auc_straight": f"{m['m3']['comparison']['Straight lines (Milestone 2)']['auc']:.2f}",
            "rule_tp": str(m["glucose_140_rule"]["tp"]),
            "model_tp_rule": str(cur["vs_glucose_rule"]["tp"]),
            "m4_pub": f"{m['m4']['table']['Curves (M3, as published)']['auc']:.3f}",
            "m4_ens": f"{m['m4']['table']['Stacked ensemble']['auc']:.3f}",
            "m4_low": f"{min(v['auc'] for k, v in m['m4']['table'].items() if k not in ('Curves, tuned', 'Curves (M3, as published)', 'Stacked ensemble', 'k-nearest neighbours')):.3f}",
            "sens_young_m2": pct(b10["straight"]["under_30"]["sensitivity"]),
        }
    )


def per_100(counts) -> list:
    """Scale counts to 100 women, rounding so they add up to exactly 100 (largest remainder)."""
    total = sum(counts)
    raw = [c / total * 100 for c in counts]
    out = [int(r) for r in raw]
    for i in sorted(range(len(raw)), key=lambda i: raw[i] - out[i], reverse=True)[: 100 - sum(out)]:
        out[i] += 1
    return out


def milestones() -> list:
    """Parse the summary table in docs/MILESTONES.md: one dict per milestone (num, name, status, done, question)."""
    rows = []
    for line in (ROOT / "docs" / "MILESTONES.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*(M\d+)\s*\|([^|]+)\|([^|]+)\|([^|]+)\|", line)
        if m:
            num, name, status, question = (s.strip() for s in m.groups())
            done = re.match(r"Done\s+(\d{4}-\d{2}-\d{2})", status)
            rows.append(
                {
                    "num": num,
                    "name": name,
                    "status": "Done"
                    if status.startswith("Done")
                    else ("In progress" if status.lower().startswith("in progress") else status.split(":")[0].strip()),
                    "done": done.group(1) if done else "",
                    "question": question,
                }
            )
    return rows


def fmt_date(iso: str) -> str:
    return dt.date.fromisoformat(iso).strftime("%b %d, %Y").replace(" 0", " ") if iso else ""


def milestone_line(rows=None) -> str:
    """One line for the top of the page, e.g. 'Milestone 4 of 11 · Model zoo' or 'All 11 milestones done · last: M11 Presentation'."""
    rows = rows or milestones()
    total = len(rows)
    active = [r for r in rows if r["status"] != "Done"]
    if active:
        r = active[0]
        return f"Milestone {r['num'][1:]} of {total} \u00b7 {r['name']}"
    last = rows[-1]
    return f"All {total} milestones done \u00b7 last: {last['num']} {last['name']} ({fmt_date(last['done'])})"


def roadmap_rows() -> str:
    """The roadmap table on the page, built from docs/MILESTONES.md so the page can't disagree with it."""
    out = []
    for r in milestones():
        cls = "pill done" if r["status"] == "Done" else "pill"
        out.append(
            f"<tr><td><b>{r['num']}</b> {html.escape(r['name'])}</td><td>{html.escape(r['question'])}</td>"
            f'<td><span class="{cls}">{html.escape(r["status"])}</span></td>'
            f'<td class="when">{html.escape(fmt_date(r["done"]) or "\u2014")}</td></tr>'
        )
    return "\n".join(out)


NOTEBOOK_INDEX_CSS = """<style>
.nbidx { list-style:none; padding:0; margin:18px 0; }
.nbidx li { background:var(--surface); border:1px solid var(--line); border-radius:12px; padding:12px 16px; margin:10px 0; }
.nbidx a { font-weight:600; text-decoration:none; }
.nbidx .num { display:inline-block; min-width:1.8em; color:var(--muted); font-weight:600; }
.nbidx p { margin:4px 0 0 1.8em; color:var(--muted); font-size:15px; }
</style>"""


def notebook_index(entries) -> str:
    """notebooks/index.html: every notebook, one line each. entries = [(stem, title)]."""
    lis = "\n".join(
        f'<li><a href="/scott/{SLUG}/notebooks/{stem}.html"><span class="num">{i}</span>{html.escape(title)}</a>'
        f"<p>{html.escape(NOTEBOOK_BLURBS.get(stem, ''))}</p></li>"
        for i, (stem, title) in enumerate(entries, 1)
    )
    body = (
        f"{NOTEBOOK_INDEX_CSS}<h1>The notebooks</h1>\n"
        f"<p>The data work, one Jupyter notebook per question, in the order it was done. Every notebook opens with a "
        f"plain-language summary, then shows each step: what we are looking for, the code, its result, how to read it, "
        f"what it means and what comes next. They are re-run from scratch by one command, so the results match the code.</p>\n"
        f'<ol class="nbidx">\n{lis}\n</ol>\n'
        f'<p><a href="/scott/{SLUG}/#notebooks">Back to the project page</a> \u00b7 '
        f'<a href="/scott/{SLUG}/#roadmap">Milestones</a> \u00b7 <a href="{REPO_URL}">Code on GitHub</a></p>'
    )
    return shell("Notebooks", body)


def build():
    out = site_dir()
    metrics = json.loads((REPORTS / "metrics.json").read_text())
    model = json.loads((REPORTS / "model.json").read_text())
    oof = pd.read_csv(REPORTS / "oof.csv")

    if out.exists():
        shutil.rmtree(out)  # the folder is ours; rebuild it from nothing
    (out / "notebooks").mkdir(parents=True)
    (out / "docs").mkdir()
    figures.save_all(out / "images")

    items, index_entries = [], []
    for i, path in enumerate(sorted((ROOT / "notebooks").glob("*.ipynb")), 1):
        title, page = render_notebook(path)
        (out / "notebooks" / f"{path.stem}.html").write_text(page, encoding="utf-8")
        title = re.sub(r"^\d+\.\s*", "", title)
        index_entries.append((path.stem, title))
        items.append(
            f'  <li><a href="notebooks/{path.stem}.html"><span class="num">{i}</span>'
            f'<span class="nbtitle">{html.escape(title)}</span></a>'
            f'<span class="blurb">{html.escape(NOTEBOOK_BLURBS.get(path.stem, ""))}</span></li>'
        )

    (out / "notebooks" / "index.html").write_text(notebook_index(index_entries), encoding="utf-8")

    for name in DOCS:
        text = (ROOT / "docs" / f"{name}.md").read_text(encoding="utf-8")
        text = re.sub(r"\]\((\w+)\.md\)", r"](\1.html)", text)  # links between the docs
        title = {
            "OVERVIEW": "Start here",
            "ENHANCEMENTS_AND_BUGS": "Enhancements and bugs",
            "MODEL_CARD": "Model card",
        }.get(name, name.replace("_", " ").title())
        (out / "docs" / f"{name}.html").write_text(shell(title, md(text)), encoding="utf-8")

    deck = ROOT / "deck" / "dist"
    if not (deck / "diabetes-prediction-deck.html").exists():
        raise SystemExit("deck/dist is missing. Run: python -m deck.build (see docs/DISASTER_RECOVERY.md)")
    shutil.copytree(
        deck, out / "deck", ignore=shutil.ignore_patterns("png")
    )  # the page links the HTML, PDF, PPTX and ZIP

    data = {
        "model": {k: model[k] for k in ["features", "median", "base_logit", "grid", "contribution", "range"]},
        "labels": LABELS,
        "cut": metrics["m5"]["published"]["cutoff"],
        "presets": {r: v["cutoff"] for r, v in metrics["m5"]["costs"]["ratios"].items()},
        "cf_limits": metrics["m6"]["counterfactual"]["5"]["limits"],
        "boot": json.loads((ROOT / "reports" / "bootstrap.json").read_text()),
        "conf": {
            a: {
                "low": v["low"],
                "high": v["high"],
                "no_wrong": metrics["m7"]["conformal"][a]["no_wrong"],
                "yes_wrong": metrics["m7"]["conformal"][a]["yes_wrong"],
            }
            for a, v in metrics["m7"]["page_thresholds"].items()
        },
        "oof": {"p": [round(float(v), 6) for v in oof["p_current"]], "y": [int(v) for v in oof["outcome"]]},
        "check": model["check"],
        "reach": json.loads((ROOT / "reports" / "reach.json").read_text()),
    }
    page = (ROOT / "site_template" / "index.html").read_text(encoding="utf-8")
    page = page.replace("__DATA__", json.dumps(data, separators=(",", ":")))
    rows = milestones()
    fill = tokens(metrics) | {
        "notebook_list": "\n".join(items),
        "roadmap_rows": roadmap_rows(),
        "milestone_line": milestone_line(rows),
        "milestone_total": str(len(rows)),
    }
    for key, value in fill.items():
        page = page.replace("{{" + key + "}}", value)
    left = re.findall(r"\{\{\w+\}\}", page)
    if left:
        raise SystemExit(f"Unfilled placeholders in template: {sorted(set(left))}")
    (out / "index.html").write_text(page, encoding="utf-8")

    # Every image the page refers to must exist.
    for src in re.findall(r'src="(images/[^"]+)"', page):
        if not (out / src).exists():
            raise SystemExit(f"index.html refers to {src}, which was not generated")

    # Portfolio rule: every generated page must carry the shared back bar, favicons and no-index tag.
    for f in out.rglob("*.html"):
        text = f.read_text(encoding="utf-8")
        for needle in ("sx-backbar", "/scott/backbar.css", "/scott/favicon.ico", 'content="noindex, nofollow"'):
            if needle not in text:
                raise SystemExit(f"{f.relative_to(out)} is missing {needle}")

    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"Site written to {out}  ({size / 1024:.0f} KB in {sum(1 for f in out.rglob('*') if f.is_file())} files)")


if __name__ == "__main__":
    build()
