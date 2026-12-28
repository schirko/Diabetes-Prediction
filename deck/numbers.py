"""Every number on a slide, read from the project's results. Nothing on a slide is typed in by hand.

`N` holds the figures; tests/test_deck.py checks them against the values quoted in FINDINGS.md, so a slide can
never disagree with the findings or with reports/metrics.json.
"""

import json

import numpy as np
import pandas as pd

from src import uncertainty as U
from src.data import ROOT, load_data

REPORTS = ROOT / "reports"

# One example woman, used on the title slide and the "how sure" slide. Her risk and range are computed, not typed.
EXAMPLE = dict(Pregnancies=2, Glucose=110, BloodPressure=70, BMI=30, DiabetesPedigreeFunction=0.4, Age=33)


def pct(x, digits=0):
    return f"{x * 100:.{digits}f}%"


def _odds_low_to_high(model, X, feature):
    g = np.array(model["grid"][feature])
    c = np.array(model["contribution"][feature])
    lo, hi = np.nanpercentile(X[feature], [10, 90])
    cl, ch = np.interp([lo, hi], g, c)
    return float(np.exp(ch - cl)), float(lo), float(hi)


def load():
    m = json.loads((REPORTS / "metrics.json").read_text())
    model = json.loads((REPORTS / "model.json").read_text())
    boot = json.loads((REPORTS / "bootstrap.json").read_text())
    X, y = load_data()

    p100 = m["m5"]["published"]["per_100"]
    costs = m["m5"]["costs"]["ratios"]
    age = m["current"]["by_age"]
    iv = m["m7"]["intervals"]
    conf = m["m7"]["conformal"]["0.1"]
    s8 = m["m8"]

    # the example woman: risk from the published model, range from the page's 200 refits
    feats = boot["features"]
    t = U.tables_from_json(boot)
    row = pd.DataFrame([EXAMPLE])[feats]
    risk = float(U.fit_current(X[feats], y).predict_proba(row)[:, 1][0])
    refits = U.risks_from_tables(t, row.to_numpy())[0]
    lo, hi = (float(v) for v in np.percentile(refits, [2.5, 97.5]))

    odds = {f: _odds_low_to_high(model, X, f) for f in ("Glucose", "BMI", "Age")}
    table = m["m4"]["table"]
    rivals = {k: v for k, v in table.items() if k != "Curves (M3, as published)"}

    return {
        "m": m,
        "model": model,
        "X": X,
        "y": y,
        "n": m["n"],
        "cases": m["cases"],
        "share": round(m["prevalence"] * 100),
        "lucky_min": round(m["lucky_split"]["min"] * 100),
        "lucky_max": round(m["lucky_split"]["max"] * 100),
        "lucky_mean": round(m["lucky_split"]["mean"] * 100),
        "lucky_orig": round(m["lucky_split"]["original_seed_accuracy"] * 100),
        "lucky_below": round(m["lucky_split"]["share_below_original"] * 100),
        "miss_insulin_n": m["missing"]["Insulin"],
        "miss_skin_n": m["missing"]["SkinThickness"],
        "miss_insulin": round(m["missing"]["Insulin"] / m["n"] * 100),
        "miss_skin": round(m["missing"]["SkinThickness"] / m["n"] * 100),
        "caught": p100["tp"],
        "missed": p100["fn"],
        "false_alarm": p100["fp"],
        "cleared": p100["tn"],
        "will_be_diagnosed": p100["tp"] + p100["fn"],
        "auc": round(m["current"]["oof_auc"], 2),
        "odds": odds,
        "rivals": rivals,
        "table": table,
        "n_rivals": len(rivals),
        "rival_lo": round(min(v["auc"] for v in rivals.values()), 2),
        "rival_hi": round(max(v["auc"] for v in rivals.values()), 2),
        "ratios": {int(k): {"cutoff": v["cutoff"], **v["per_100"]} for k, v in costs.items()},
        "cut_default": m["m5"]["published"]["cutoff"],
        "age_bands": [
            {"band": a["band"], "auc": round(a["auc"], 2), "prev": round(a["prevalence"] * 100)} for a in age
        ],
        "width_med": round(iv["median_width"] * 100),
        "width_p10": round(iv["p10_width"] * 100),
        "width_p90": round(iv["p90_width"] * 100),
        "zone_no": round(conf["no"] * 100),
        "zone_unsure": round(conf["uncertain"] * 100),
        "zone_yes": round(conf["yes"] * 100),
        "no_wrong": round(conf["no_wrong"] * 100),
        "yes_wrong": round(conf["yes_wrong"] * 100),
        "coverage": round(m["m7"]["coverage"]["coverage_mean"] * 100),
        "woman": {
            **EXAMPLE,
            "risk": risk,
            "lo": lo,
            "hi": hi,
            "risk_pct": round(risk * 100),
            "lo_pct": round(lo * 100),
            "hi_pct": round(hi * 100),
        },
        "out_n": s8["n"],
        "out_cases": s8["positives"],
        "out_prev": round(s8["prevalence"] * 100, 1),
        "out_pred": round(s8["calibration"]["mean_predicted"] * 100),
        "out_obs": round(s8["calibration"]["observed"] * 100, 1),
        "out_times": round(s8["calibration"]["mean_predicted"] / s8["calibration"]["observed"], 1),
        "out_auc": round(s8["auc"]["value"], 2),
        "pima_auc": round(m["current"]["oof_auc"], 2),
        "out_flagged": round(s8["cutoffs"]["5"]["flagged"] * 100),
        "pima_flagged": round(s8["cutoffs_pima"]["5"]["flagged"] * 100),
        "out_bands": s8["bands"],
    }


N = load()
