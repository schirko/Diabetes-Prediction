"""Checks that guard the claims the project makes. Run with: python -m pytest"""

import json
import math

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from src import uncertainty
from src.data import FEATURES, ROOT, ZERO_MEANS_MISSING, load_data, load_raw
from src.evaluate import confusion_at, export_model
from src.modeling import LEFT_OUT, current_features, logistic


def test_zeros_become_missing():
    X, y = load_data()
    raw = load_raw()
    assert X.shape == (768, 8) and int(y.sum()) == 268
    for col in ZERO_MEANS_MISSING:
        assert X[col].isna().sum() == (raw[col] == 0).sum()
        assert (X[col].dropna() > 0).all()
    assert X["Pregnancies"].isna().sum() == 0  # zero pregnancies is a real value


def test_exported_model_matches_scikit_learn():
    """The web page rebuilds predictions from model.json; that maths must equal the pipeline's."""
    X, y = load_data()
    m = export_model(X, y)
    pipe = logistic().fit(X, y)
    expected = pipe.predict_proba(X)[:, 1]
    filled = X.fillna(dict(zip(FEATURES, m["median"]))).to_numpy()
    z = m["intercept"] + ((filled - np.array(m["mean"])) / np.array(m["scale"])) @ np.array(m["coef"])
    assert np.allclose(1 / (1 + np.exp(-z)), expected, atol=1e-9)


def test_current_model_leaves_out_insulin_and_skinfold():
    X, y = load_data()
    cols = current_features(FEATURES)
    assert len(cols) == 6 and not set(LEFT_OUT) & set(cols)
    m = export_model(X[cols], y)
    assert m["features"] == cols
    expected = logistic().fit(X[cols], y).predict_proba(X[cols])[:, 1]
    filled = X[cols].fillna(dict(zip(cols, m["median"]))).to_numpy()
    z = m["intercept"] + ((filled - np.array(m["mean"])) / np.array(m["scale"])) @ np.array(m["coef"])
    assert np.allclose(1 / (1 + np.exp(-z)), expected, atol=1e-9)


def test_curves_export_matches_scikit_learn():
    """The page runs the curves model from lookup tables; that must equal scikit-learn's answer."""
    from src import nonlinear as nl

    X, y = load_data()
    Xc = X[current_features(FEATURES)]
    m = nl.export_curves_model(Xc, y)
    expected = nl.curves_model().fit(Xc, y).predict_proba(Xc)[:, 1]
    got = nl.predict_from_export(m, Xc.fillna(Xc.median()).to_numpy())
    assert np.abs(got - expected).max() < 1e-4
    assert m["features"] == list(Xc.columns)


def test_every_missing_data_strategy_runs_and_never_sees_a_gap():
    from src.missing import strategies

    X, y = load_data()
    for name, model in strategies().items():
        p = model.fit(X.iloc[:300], y.iloc[:300]).predict_proba(X.iloc[300:400])[:, 1]
        assert np.isfinite(p).all() and ((p >= 0) & (p <= 1)).all(), name


def test_corrected_ttest():
    """With no correction term it must equal an ordinary paired t-test; the correction can only widen it."""
    from scipy import stats

    from src.contest import corrected_ttest

    rng = np.random.default_rng(0)
    a, b = rng.normal(0.85, 0.02, 15), rng.normal(0.84, 0.02, 15)
    plain = corrected_ttest(a, b, n_train=1, n_test=0)
    assert math.isclose(plain["p"], stats.ttest_rel(a, b).pvalue, rel_tol=1e-9)
    assert corrected_ttest(a, b, n_train=614, n_test=154)["p"] > plain["p"]
    assert corrected_ttest(a, a, 614, 154)["diff"] == 0


def test_confusion_counts_add_up():
    y = np.array([1, 1, 0, 0, 1])
    p = np.array([0.9, 0.2, 0.6, 0.1, 0.5])
    c = confusion_at(y, p, 0.5)
    assert (c["tp"], c["fn"], c["fp"], c["tn"]) == (2, 1, 1, 1)
    assert math.isclose(c["sensitivity"], 2 / 3)


def test_saved_threshold_meets_the_screening_target():
    path = ROOT / "reports" / "metrics.json"
    if not path.exists():
        return
    m = json.loads(path.read_text())
    assert m["threshold_screening"]["sensitivity"] >= m["target_sensitivity"]
    assert m["current"]["threshold_screening"]["sensitivity"] >= m["target_sensitivity"]
    published = json.loads((ROOT / "reports" / "model.json").read_text())
    assert published["features"] == m["current"]["features"]
    assert m["threshold_default"]["tp"] + m["threshold_default"]["fn"] == m["cases"]


def test_cost_based_cutoff_formula():
    from src import decision

    assert decision.cutoff_for_ratio(5) == 0.17
    assert decision.cutoff_for_ratio(2) == 0.33
    assert decision.cutoff_for_ratio(10) == 0.09
    assert abs(decision.implied_ratio(0.28) - 18 / 7) < 1e-9


def test_published_per_100_counts_add_up():
    m5 = json.loads((ROOT / "reports" / "metrics.json").read_text())["m5"]
    for v in m5["costs"]["ratios"].values():
        assert sum(v["per_100"][k] for k in ("tp", "fn", "fp", "tn")) == 100
    p = m5["published"]
    assert sum(p["per_100"][k] for k in ("tp", "fn", "fp", "tn")) == 100


def test_cost_based_cutoff_is_near_the_cheapest():
    m5 = json.loads((ROOT / "reports" / "metrics.json").read_text())["m5"]
    for v in m5["costs"]["ratios"].values():
        low, high = v["empirical_best"]["low"], v["empirical_best"]["high"]
        assert low - 1e-9 <= v["cutoff"] <= high + 1e-9


def test_exact_contributions_add_up_to_the_prediction():
    from src import explain
    from src import nonlinear as nl
    from src.modeling import current_features

    X, y = load_data()
    Xc = X[current_features(FEATURES)]
    m = nl.export_curves_model(Xc, y)
    contrib = explain.contributions_exact(m, Xc.head(20))
    z = m["base_logit"] + contrib.sum(axis=1).to_numpy()
    p = nl.predict_from_export(m, Xc.head(20).fillna(Xc.median()).to_numpy())
    assert np.allclose(1 / (1 + np.exp(-z)), p, atol=1e-9)


def test_counterfactual_is_the_smallest_change_that_clears_her():
    from src import explain
    from src import nonlinear as nl
    from src.modeling import current_features

    X, y = load_data()
    Xc = X[current_features(FEATURES)]
    m = nl.export_curves_model(Xc, y)
    woman = {
        "Pregnancies": 2,
        "Glucose": 122,
        "BloodPressure": 72.0,
        "BMI": 31.0,
        "DiabetesPedigreeFunction": 0.45,
        "Age": 30,
    }
    vals = [woman[f] for f in m["features"]]
    cut = 0.33
    out = explain.counterfactual(m, vals, cut, "Glucose", 20.0)
    assert out["needed"] == 10.0 and out["risk"] < cut
    one_less = vals.copy()
    one_less[m["features"].index("Glucose")] -= out["needed"] - 1
    assert explain._z(m, one_less) >= np.log(cut / (1 - cut))  # one step earlier she is still flagged
    assert explain.counterfactual(m, vals, 0.17, "Glucose", 20.0)["needed"] is None


def test_shap_matches_the_exact_contributions():
    m6 = json.loads((ROOT / "reports" / "metrics.json").read_text())["m6"]
    assert m6["shap"]["max_abs_difference"] < 0.01
    assert m6["boosted"]["spearman"] > 0.8


def test_conformal_thresholds_on_a_toy_example():
    p = np.array([0.05, 0.10, 0.20, 0.30, 0.40, 0.45, 0.60, 0.70, 0.80, 0.90])
    y = np.array([0, 0, 0, 1, 0, 0, 1, 1, 1, 1])
    th = uncertainty.class_thresholds(p, y, 0.2)
    assert abs(th["low"] - 0.30) < 1e-9 and abs(th["high"] - 0.45) < 1e-9
    assert list(uncertainty.conformal_calls([0.10, 0.35, 0.50], th)) == [0, 2, 1]


def test_page_ranges_come_from_the_exported_tables():
    t = uncertainty.tables_from_json(json.loads((ROOT / "reports" / "bootstrap.json").read_text()))
    X, y = load_data()
    Xc = X[current_features(FEATURES)]
    rows = Xc.fillna(Xc.median())[t["features"]].to_numpy()[:50]
    p = uncertainty.risks_from_tables(t, rows)
    assert p.shape[1] == 200 and ((p > 0) & (p < 1)).all()
    lo, hi = np.percentile(p, 2.5, axis=1), np.percentile(p, 97.5, axis=1)
    assert (lo <= hi).all()


def test_m7_coverage_is_near_its_targets():
    m7 = json.loads((ROOT / "reports" / "metrics.json").read_text())["m7"]
    for a, c in m7["conformal"].items():
        assert abs(c["cov0"] - c["target"]) < 0.03 and abs(c["cov1"] - c["target"]) < 0.03
    assert m7["coverage"]["coverage_mean"] > 0.85  # the range under-covers its 95% label, but not badly


def test_nhanes_table_and_frozen_model():
    from src import external

    nh = external.load_table()
    assert len(nh) == 961 and int(nh["Outcome"].sum()) == 37
    assert nh["Age"].min() >= 21 and nh["Glucose"].between(30, 600).all()
    model, cols = external.frozen_model()
    p = external.predict(model, cols, nh)  # family history is absent in NHANES, so it is filled by the model
    assert p.shape == (961,) and ((p > 0) & (p < 1)).all()
    m8 = json.loads((ROOT / "reports" / "metrics.json").read_text())["m8"]
    assert abs(m8["auc"]["value"] - roc_auc_score(nh["Outcome"], p)) < 1e-9
    assert m8["auc"]["low"] > 0.75 and m8["calibration"]["mean_predicted"] > 5 * m8["calibration"]["observed"]


def test_m9_structure_results_and_page_distance():
    from src import structure

    m9 = json.loads((ROOT / "reports" / "metrics.json").read_text())["m9"]
    assert all(v["stability"] < 0.8 for v in m9["scan"].values())  # no group holds steady
    for kind in ["member", "distance", "anomaly"]:
        assert m9["feature_test"][kind]["p"] > 0.05 and m9["feature_test"][kind]["diff"] < 0.002  # no real improvement
    assert m9["trim_test"]["low"] < 0 < m9["trim_test"]["high"]
    assert (
        m9["eight_inputs"]["insulin_846"]["rank_of_768"] <= 10
        and m9["eight_inputs"]["skinfold_99"]["rank_of_768"] <= 10
    )
    # the page's distance reference must agree with the Python one, and about 5% of Pima women lie beyond its 95th percentile
    X, _ = load_data()
    ref = structure.reference(X)
    ex = json.loads((ROOT / "reports" / "reach.json").read_text())
    assert abs(ex["q95"] - ref["q95"]) < 1e-9
    d = structure.distance(ex, X)
    assert abs((d > ex["q95"]).mean() - 0.05) < 0.01
    # a woman with very unusual numbers is far beyond the line; a typical woman is not
    odd = pd.DataFrame(
        [{"Pregnancies": 0, "Glucose": 57, "BloodPressure": 30, "BMI": 55, "DiabetesPedigreeFunction": 2.3, "Age": 67}]
    )
    assert structure.distance(ex, odd)[0] > ex["q99"]


def test_model_card_numbers_match_the_metrics():
    import re

    card = (ROOT / "docs" / "MODEL_CARD.md").read_text(encoding="utf-8")
    m = json.loads((ROOT / "reports" / "metrics.json").read_text())
    cur = m["current"]
    assert f"{cur['oof_auc']:.2f} (95% interval {cur['oof_auc_ci'][0]:.2f} to {cur['oof_auc_ci'][1]:.2f})" in card
    assert f"| Calibration slope (1.0 is ideal) | {cur['calibration']['slope']:.2f} |" in card
    pub = m["m5"]["published"]
    assert f"{pub['cutoff'] * 100:.0f}% cut-off" in card
    per = pub["per_100"]
    assert f"{per['tp']} caught, {per['fn']} missed, {per['fp']} false alarms, {per['tn']} correctly cleared" in card
    for band in cur["by_age"]:
        assert re.search(rf"\| {re.escape(band['band'])} \| {band['n']} \| {band['auc']:.2f} \|", card), band["band"]
    ext = m["m8"]
    assert f"{ext['auc']['value']:.2f} ({ext['auc']['low']:.2f} to {ext['auc']['high']:.2f})" in card
    assert (
        f"{ext['calibration']['mean_predicted'] * 100:.0f}% against {ext['calibration']['observed'] * 100:.1f}%" in card
    )


def test_tracking_headline_has_the_numbers_worth_comparing():
    from src import tracking

    m = json.loads((ROOT / "reports" / "metrics.json").read_text())
    h = tracking.headline(m)
    assert 0.8 < h["auc"] < 0.9 and h["auc_low"] < h["auc"] < h["auc_high"]
    assert all(isinstance(v, float) for v in h.values())
