"""The numbers the deck must show, as written in FINDINGS.md. The build and the tests stop if the results ever drift from them."""

from .numbers import N

EXPECTED = {
    "n": 768,
    "cases": 268,
    "share": 35,
    "lucky_min": 68,
    "lucky_max": 84,
    "lucky_mean": 77,
    "lucky_orig": 81,
    "lucky_below": 88,
    "miss_insulin_n": 374,
    "miss_insulin": 49,
    "miss_skin": 30,
    "caught": 33,
    "missed": 2,
    "false_alarm": 30,
    "cleared": 35,
    "will_be_diagnosed": 35,
    "auc": 0.85,
    "n_rivals": 9,
    "rival_lo": 0.83,
    "rival_hi": 0.85,
    "width_med": 19,
    "zone_no": 42,
    "zone_unsure": 33,
    "zone_yes": 25,
    "no_wrong": 7,
    "yes_wrong": 25,
    "coverage": 91,
    "out_n": 961,
    "out_cases": 37,
    "out_prev": 3.9,
    "out_pred": 25,
    "out_obs": 3.9,
    "out_auc": 0.88,
    "pima_auc": 0.85,
    "out_flagged": 45,
    "pima_flagged": 62,
}
ODDS = {"Glucose": 25.6, "BMI": 6.2, "Age": 5.5}  # FINDINGS 4
CUTOFFS = {2: (0.33, 28), 5: (0.17, 33), 10: (0.09, 34)}  # FINDINGS 7: cut-off, cases caught per 100 women
AGE_AUC = [0.85, 0.80, 0.79]
AGE_PREV = [21, 49, 50]  # FINDINGS 8


def rule_gap():
    m = N["m"]
    return (
        m["glucose_140_rule"]["tp"],
        m["glucose_140_rule"]["fp"],
        m["current"]["vs_glucose_rule"]["tp"],
        m["current"]["vs_glucose_rule"]["fp"],
    )


def problems():
    bad = [f"{k}: slide says {N[k]}, FINDINGS says {v}" for k, v in EXPECTED.items() if N[k] != v]
    bad += [f"odds {k}: {round(N['odds'][k][0], 1)} != {v}" for k, v in ODDS.items() if round(N["odds"][k][0], 1) != v]
    bad += [
        f"cut-off at {r}x: {(N['ratios'][r]['cutoff'], N['ratios'][r]['tp'])} != {v}"
        for r, v in CUTOFFS.items()
        if (N["ratios"][r]["cutoff"], N["ratios"][r]["tp"]) != v
    ]
    bad += [
        f"age band {i}: {(b['auc'], b['prev'])} != {(AGE_AUC[i], AGE_PREV[i])}"
        for i, b in enumerate(N["age_bands"])
        if (b["auc"], b["prev"]) != (AGE_AUC[i], AGE_PREV[i])
    ]
    if rule_gap() != (135, 62, 156, 64):  # FINDINGS 9: 135 vs 156 cases, 62 vs 64 false alarms
        bad.append(f"glucose-rule comparison {rule_gap()} != (135, 62, 156, 64)")
    return bad


def check():
    bad = problems()
    if bad:
        raise SystemExit("The deck's numbers no longer match FINDINGS.md:\n  " + "\n  ".join(bad))
