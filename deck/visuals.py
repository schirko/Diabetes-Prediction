"""One picture per slide, drawn large and plain for a projector. All numbers come from deck.numbers.N."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

from .numbers import N

for f in font_manager.findSystemFonts():
    if "/inter/Inter-" in f.replace("\\", "/") and "Italic" not in f and "Display" not in f:
        font_manager.fontManager.addfont(f)

GREEN, WARM, INK, MUTED, GRID = "#23855A", "#B26B16", "#1C211E", "#5F6762", "#E6E4DC"
SOFT_GREEN, SOFT_WARM, GREY = "#BFE0CF", "#EBCB9E", "#D5D3CB"
W, H = 11.0, 6.4  # inches; saved at 200 dpi = 2200 x 1280

plt.rcParams.update(
    {
        "font.family": ["Inter", "DejaVu Sans"],
        "font.size": 20,
        "text.color": INK,
        "axes.labelcolor": MUTED,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.edgecolor": GRID,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 1.4,
    }
)


def _fig(left=0.02, bottom=0.04, right=0.98, top=0.96, **kw):
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.patch.set_alpha(0)
    ax = fig.add_axes([left, bottom, right - left, top - bottom], **kw)
    ax.patch.set_alpha(0)
    return fig, ax


def _bare(ax):
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks([])
    ax.set_yticks([])


def _people(ax, x0, y0, counts, colors, cols=10, step=1.0, size=620):
    """A grid of 100 dots filled in order: counts[i] dots in colors[i]."""
    seq = [c for cnt, c in zip(counts, colors) for _ in range(cnt)]
    for i, c in enumerate(seq):
        r, col = divmod(i, cols)
        ax.scatter(x0 + col * step, y0 - r * step, s=size, color=c, edgecolor="white", linewidth=2, zorder=3)


def s1_meter():
    w = N["woman"]
    fig, ax = _fig(left=0.04, right=0.96)
    _bare(ax)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 10)
    ax.add_patch(FancyBboxPatch((0, 5.2), 100, 1.5, boxstyle="round,pad=0,rounding_size=0.7", fc=GRID, ec="none"))
    cut = N["cut_default"] * 100
    ax.add_patch(
        FancyBboxPatch((cut, 5.2), 100 - cut, 1.5, boxstyle="round,pad=0,rounding_size=0.7", fc=SOFT_WARM, ec="none")
    )
    ax.plot([cut, cut], [4.7, 7.2], color=WARM, lw=3)
    ax.text(cut, 7.55, f"test cut-off {cut:.0f}%", color=WARM, ha="center", fontsize=19, fontweight="bold")
    ax.plot([w["lo"] * 100, w["hi"] * 100], [5.95, 5.95], color=GREEN, lw=18, solid_capstyle="round", alpha=0.45)
    ax.scatter([w["risk"] * 100], [5.95], s=1300, color=GREEN, edgecolor="white", linewidth=4, zorder=5)
    ax.text(
        w["risk"] * 100, 3.3, f"her risk: {w['risk_pct']}%", ha="center", fontsize=30, fontweight="bold", color=GREEN
    )
    ax.text(
        w["risk"] * 100, 2.4, f"likely between {w['lo_pct']}% and {w['hi_pct']}%", ha="center", fontsize=20, color=MUTED
    )
    for v in (0, 25, 50, 75, 100):
        ax.text(v, 4.45, f"{v}%", ha="center", fontsize=15, color=MUTED)
    ax.text(
        0,
        0.9,
        f"A woman aged {w['Age']}, glucose {w['Glucose']}, BMI {w['BMI']}, blood pressure {w['BloodPressure']},\n"
        f"{w['Pregnancies']} pregnancies, family-history score {w['DiabetesPedigreeFunction']:.2f}",
        fontsize=17,
        color=MUTED,
        va="center",
        linespacing=1.5,
    )
    return fig


def s2_people():
    fig, ax = _fig()
    _bare(ax)
    ax.set_xlim(-8.6, 10.6)
    ax.set_ylim(-9.6, 1.4)
    ax.text(-8.2, -3.1, f"{N['n']}", fontsize=96, fontweight="bold", color=INK, va="center", ha="left")
    ax.text(-8.0, -5.7, "women", fontsize=30, color=MUTED, va="center", ha="left")
    _people(ax, 0, 0, [N["share"], 100 - N["share"]], [GREEN, GREY], size=1250, step=1.02)
    ax.text(5.4, -10.1, "", fontsize=1)
    ax.text(0, -10.6, "", fontsize=1)
    ax.scatter([0.0], [-10.4], s=420, color=GREEN)
    ax.text(0.4, -10.4, f"{N['share']} in every 100 were later diagnosed", va="center", fontsize=18)
    ax.set_ylim(-11.2, 0.8)
    return fig


def s3_lucky():
    acc = np.array(N["m"]["lucky_split"]["all"]) * 100
    fig, ax = _fig(bottom=0.16)
    ax.hist(acc, bins=np.arange(67.5, 85.5, 1.3), color=GREEN, alpha=0.88, edgecolor="white", linewidth=3)
    top = ax.get_ylim()[1] * 1.45
    ax.set_ylim(0, top)
    ax.axvline(N["lucky_orig"], color=WARM, lw=4)
    ax.text(
        N["lucky_orig"] + 0.35,
        top * 0.97,
        f"the original\nsplit: {N['lucky_orig']}%",
        color=WARM,
        fontsize=24,
        fontweight="bold",
        va="top",
    )
    ax.axvline(N["m"]["lucky_split"]["mean"] * 100, color=INK, lw=2.5)
    ax.text(
        N["m"]["lucky_split"]["mean"] * 100 - 0.35,
        top * 0.97,
        f"average\n{N['lucky_mean']}%",
        color=INK,
        fontsize=24,
        fontweight="bold",
        va="top",
        ha="right",
    )
    ax.set_xlabel("Accuracy on the test women, over 200 different random splits (%)", fontsize=18)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="x", labelsize=18)
    return fig


def s4_missing():
    names = ["Insulin", "Skinfold thickness", "Blood pressure", "BMI", "Glucose"]
    keys = ["Insulin", "SkinThickness", "BloodPressure", "BMI", "Glucose"]
    vals = [N["m"]["missing"][k] / N["n"] * 100 for k in keys]
    fig, ax = _fig(left=0.27, bottom=0.08, top=0.9)
    y = np.arange(len(names))[::-1]
    bars = ax.barh(y, vals, height=0.62, color=[WARM, WARM, GREY, GREY, GREY])
    for yy, v, k in zip(y, vals, keys):
        ax.text(
            v + 1.2, yy, f"{v:.0f}%" if v >= 1 else f"{v:.1f}%", va="center", fontsize=24, fontweight="bold", color=INK
        )
    ax.set_yticks(y, names)
    ax.tick_params(axis="y", labelsize=22, length=0)
    ax.set_xticks([])
    ax.set_xlim(0, 62)
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.set_title("Share of women with no real reading", loc="left", fontsize=17, color=MUTED, pad=10)
    return fig


def s5_hundred():
    fig, ax = _fig()
    _bare(ax)
    ax.set_xlim(-0.8, 20.5)
    ax.set_ylim(-10.2, 1.0)
    order = [N["caught"], N["missed"], N["false_alarm"], N["cleared"]]
    cols = [GREEN, "#8A3B12", SOFT_WARM, GREY]
    _people(ax, 0, 0, order, cols, size=1150, step=1.0)
    lab = [
        (f"{N['caught']}", "caught", GREEN),
        (f"{N['missed']}", "missed", "#8A3B12"),
        (f"{N['false_alarm']}", "false alarms", WARM),
        (f"{N['cleared']}", "correctly cleared", MUTED),
    ]
    for i, (n, t, c) in enumerate(lab):
        yy = -1.0 - i * 1.9
        ax.scatter([11.6], [yy], s=520, color=cols[i], edgecolor="white", linewidth=2)
        ax.text(12.3, yy, n, fontsize=34, fontweight="bold", color=c, va="center")
        ax.text(13.9, yy, t, fontsize=17, color=INK, va="center")
    ax.text(
        0,
        -10.2,
        f"Out of every 100 women like these, {N['will_be_diagnosed']} will be diagnosed within five years.",
        fontsize=16,
        color=MUTED,
        va="center",
    )
    return fig


def s6_drivers():
    o = N["odds"]
    names = [
        f"Blood sugar\n(glucose {o['Glucose'][1]:.0f} to {o['Glucose'][2]:.0f})",
        f"Weight\n(BMI {o['BMI'][1]:.0f} to {o['BMI'][2]:.0f})",
        f"Age\n({o['Age'][1]:.0f} to {o['Age'][2]:.0f} years)",
    ]
    vals = [o["Glucose"][0], o["BMI"][0], o["Age"][0]]
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.patch.set_alpha(0)
    ax = fig.add_axes([0.25, 0.44, 0.7, 0.44])
    ax.patch.set_alpha(0)
    y = np.arange(3)[::-1]
    ax.barh(y, vals, height=0.6, color=[GREEN, "#59A982", "#8CC4A8"])
    for yy, v in zip(y, vals):
        ax.text(v + 0.5, yy, f"×{v:.1f}", va="center", fontsize=28, fontweight="bold")
    ax.set_yticks(y, names)
    ax.tick_params(axis="y", labelsize=17, length=0)
    ax.set_xticks([])
    ax.set_xlim(0, 33)
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)
    fig.text(0.25, 0.93, "How much the odds multiply from a low to a high reading", fontsize=17, color=MUTED)
    ax2 = fig.add_axes([0.25, 0.08, 0.7, 0.25])
    ax2.patch.set_alpha(0)
    ages = N["m"]["m3"]["age_fit"]
    labels = list(ages.keys())
    rates = [ages[k]["actual"] * 100 for k in labels]
    ax2.bar(range(len(labels)), rates, color=[GREEN if r < 60 else WARM for r in rates], width=0.7)
    ax2.set_xticks(range(len(labels)), labels, fontsize=13)
    ax2.set_yticks([])
    ax2.spines["left"].set_visible(False)
    top = int(np.argmax(rates))
    ax2.text(top, rates[top] + 4, f"{rates[top]:.0f}%", ha="center", fontsize=15, fontweight="bold")
    ax2.text(len(labels) - 1, rates[-1] + 4, f"{rates[-1]:.0f}%", ha="center", fontsize=15, fontweight="bold")
    ax2.set_ylim(0, 92)
    ax2.set_title("Share diagnosed, by age band: rises, then falls", loc="left", fontsize=15, color=MUTED, pad=4)
    return fig


def s7_contest():
    t = N["table"]
    order = sorted(t.items(), key=lambda kv: -kv[1]["auc"])
    names = [k for k, _ in order]
    fig, ax = _fig(left=0.30, bottom=0.15, right=0.97)
    y = np.arange(len(order))[::-1]
    for yy, (k, v) in zip(y, order):
        pub = "published" in k.lower() or k == "Curves (M3, as published)"
        c = GREEN if k in ("Curves (M3, as published)", "Curves, tuned") else GREY
        ax.plot([v["auc_low"], v["auc_high"]], [yy, yy], color=c, lw=7, solid_capstyle="round", alpha=0.7)
        ax.scatter(
            [v["auc"]], [yy], s=330, color=GREEN if c == GREEN else MUTED, edgecolor="white", linewidth=2.5, zorder=4
        )
        ax.text(0.915, yy, f"{v['auc']:.2f}", va="center", fontsize=20, fontweight="bold" if c == GREEN else None)
    ax.set_yticks(y, [n.replace("Curves (M3, as published)", "Curves (published)") for n in names])
    ax.tick_params(axis="y", labelsize=17, length=0)
    ax.set_xlim(0.76, 0.935)
    ax.set_xticks([0.78, 0.82, 0.86, 0.90])
    ax.tick_params(axis="x", labelsize=16)
    ax.set_xlabel("Score on unseen women (AUC); bar = 95% range", fontsize=16)
    ax.spines["left"].set_visible(False)
    ax.text(0.915, len(order) - 0.35, "AUC", fontsize=15, color=MUTED)
    ax.set_ylim(-0.7, len(order) - 0.2)
    return fig


def s8_cutoffs():
    fig, ax = _fig()
    ratios = [2, 5, 10]
    x = np.arange(3)
    for i, r in enumerate(ratios):
        d = N["ratios"][r]
        ax.bar(i - 0.2, d["tp"], width=0.36, color=GREEN)
        ax.bar(i + 0.2, d["fp"], width=0.36, color=SOFT_WARM)
        ax.text(i - 0.2, d["tp"] + 1.2, f"{d['tp']}", ha="center", fontsize=26, fontweight="bold", color=GREEN)
        ax.text(i + 0.2, d["fp"] + 1.2, f"{d['fp']}", ha="center", fontsize=26, fontweight="bold", color=WARM)
        ax.text(i, -9.5, f"cut-off {d['cutoff'] * 100:.0f}%", ha="center", fontsize=22, fontweight="bold")
        ax.text(
            i,
            -15.5,
            f"miss = {r}× a false alarm" if r != 5 else f"miss = {r}× a false alarm (used)",
            ha="center",
            fontsize=16,
            color=MUTED,
        )
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.set_ylim(-18, 56)
    ax.set_xlim(-0.6, 2.6)
    ax.scatter([-0.55], [53], s=300, color=GREEN)
    ax.text(-0.42, 53, f"cases caught (of {N['will_be_diagnosed']})", va="center", fontsize=16)
    ax.scatter([1.1], [53], s=300, color=SOFT_WARM)
    ax.text(1.23, 53, "false alarms (of 65 healthy women)", va="center", fontsize=16)
    return fig


def s9_age():
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.patch.set_alpha(0)
    ax = fig.add_axes([0.08, 0.17, 0.88, 0.71])
    ax.patch.set_alpha(0)
    bands = N["age_bands"]
    labels = [b["band"].replace(" to ", "–").replace("and over", "+").replace("45 +", "45+") for b in bands]
    labels = ["21–29", "30–44", "45 and over"]
    aucs = [b["auc"] for b in bands]
    ax.bar(range(3), aucs, width=0.56, color=[GREEN, "#59A982", WARM])
    for i, a in enumerate(aucs):
        ax.text(i, a + 0.012, f"{a:.2f}", ha="center", fontsize=34, fontweight="bold")
    ax.set_ylim(0.5, 0.93)
    ax.set_xlim(-0.6, 2.6)
    ax.set_xticks(range(3), [f"{l}\n{b['prev']}% diagnosed" for l, b in zip(labels, bands)], fontsize=21)
    ax.tick_params(axis="x", length=0, pad=10)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_title("How well it ranks women in each age band (AUC)", loc="left", fontsize=17, color=MUTED, pad=8)
    return fig


def s10_sure():
    w = N["woman"]
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.patch.set_alpha(0)
    ax = fig.add_axes([0.03, 0.56, 0.94, 0.38])
    ax.patch.set_alpha(0)
    _bare(ax)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 4)
    ax.add_patch(FancyBboxPatch((0, 1.5), 100, 1.0, boxstyle="round,pad=0,rounding_size=0.5", fc=GRID, ec="none"))
    ax.plot([w["lo"] * 100, w["hi"] * 100], [2.0, 2.0], color=GREEN, lw=16, solid_capstyle="round", alpha=0.45)
    ax.scatter([w["risk"] * 100], [2.0], s=900, color=GREEN, edgecolor="white", linewidth=3.5, zorder=5)
    ax.text(w["lo"] * 100 - 1.5, 2.0, f"{w['lo_pct']}%", ha="right", va="center", fontsize=22, color=MUTED)
    ax.text(w["hi"] * 100 + 1.5, 2.0, f"{w['hi_pct']}%", ha="left", va="center", fontsize=22, color=MUTED)
    ax.text(w["risk"] * 100, 3.3, f"{w['risk_pct']}%", ha="center", fontsize=28, fontweight="bold", color=GREEN)
    ax.text(
        0,
        0.45,
        f"Her range is {w['hi_pct'] - w['lo_pct']} points wide. The typical woman's is {N['width_med']}.",
        fontsize=18,
        color=MUTED,
        va="center",
    )
    ax2 = fig.add_axes([0.03, 0.10, 0.94, 0.34])
    ax2.patch.set_alpha(0)
    _bare(ax2)
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 4)
    parts = [
        (N["zone_no"], SOFT_GREEN, GREEN, "confident no"),
        (N["zone_unsure"], GREY, MUTED, "too uncertain"),
        (N["zone_yes"], SOFT_WARM, WARM, "confident yes"),
    ]
    x = 0
    for v, fc, tc, lab in parts:
        ax2.add_patch(plt.Rectangle((x, 1.7), v, 1.4, fc=fc, ec="white", lw=3))
        ax2.text(x + v / 2, 2.4, f"{v}%", ha="center", va="center", fontsize=28, fontweight="bold", color=INK)
        ax2.text(x + v / 2, 1.1, lab, ha="center", va="center", fontsize=18, color=tc, fontweight="bold")
        x += v
    ax2.text(N["zone_no"] / 2, 0.35, f"wrong {N['no_wrong']}% of the time", ha="center", fontsize=15, color=MUTED)
    ax2.text(
        N["zone_no"] + N["zone_unsure"] + N["zone_yes"] / 2,
        0.35,
        f"wrong {N['yes_wrong']}% of the time",
        ha="center",
        fontsize=15,
        color=MUTED,
    )
    return fig


def s11_shift():
    bands = N["out_bands"]
    keys = list(bands.keys())
    labels = ["under 10%", "10–30%", "30–60%", "60%+"]
    pred = [bands[k]["mean_predicted"] * 100 for k in keys]
    obs = [bands[k]["observed"] * 100 for k in keys]
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.patch.set_alpha(0)
    ax = fig.add_axes([0.07, 0.17, 0.90, 0.58])
    ax.patch.set_alpha(0)
    x = np.arange(4)
    ax.bar(x - 0.2, pred, width=0.36, color=SOFT_WARM)
    ax.bar(x + 0.2, obs, width=0.36, color=GREEN)
    for i in range(4):
        ax.text(i - 0.2, pred[i] + 2, f"{pred[i]:.0f}%", ha="center", fontsize=22, fontweight="bold", color=WARM)
        ax.text(
            i + 0.2,
            obs[i] + 2,
            f"{obs[i]:.0f}%" if obs[i] >= 1 else f"{obs[i]:.1f}%",
            ha="center",
            fontsize=22,
            fontweight="bold",
            color=GREEN,
        )
    ax.set_xticks(x, labels, fontsize=19)
    ax.tick_params(axis="x", length=0)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_ylim(0, 92)
    ax.set_xlabel("The risk the model predicted, in four groups of the 961 US women", fontsize=16)
    fig.text(0.07, 0.90, f"Average predicted {N['out_pred']}%", fontsize=32, fontweight="bold", color=WARM)
    fig.text(0.07, 0.815, f"Actually diagnosed {N['out_obs']}%", fontsize=32, fontweight="bold", color=GREEN)
    fig.patches.append(plt.Circle((0.62, 0.885), 0.011, transform=fig.transFigure, color=SOFT_WARM))
    fig.text(0.64, 0.875, "predicted", fontsize=18)
    fig.patches.append(plt.Circle((0.62, 0.825), 0.011, transform=fig.transFigure, color=GREEN))
    fig.text(0.64, 0.815, "actual", fontsize=18)
    return fig


def a1_drivers():
    p = N["m"]["m6"]["permutation"]
    names = {
        "Glucose": "Glucose",
        "BMI": "BMI",
        "Age": "Age",
        "DiabetesPedigreeFunction": "Family history",
        "Pregnancies": "Pregnancies",
        "BloodPressure": "Blood pressure",
    }
    order = sorted(p, key=lambda k: -p[k]["mean"])
    fig, ax = _fig(left=0.24, top=0.9)
    y = np.arange(len(order))[::-1]
    ax.barh(y, [max(p[k]["mean"], 0) for k in order], height=0.6, color=GREEN)
    for yy, k in zip(y, order):
        ax.text(max(p[k]["mean"], 0) + 0.004, yy, f"{p[k]['mean']:.3f}", va="center", fontsize=19)
    ax.set_yticks(y, [names[k] for k in order])
    ax.tick_params(axis="y", labelsize=20, length=0)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.set_xlim(0, 0.21)
    ax.set_title("How much the score drops when one measurement is scrambled", loc="left", fontsize=16, color=MUTED)
    return fig


def a2_maps():
    import pandas as pd

    from .numbers import ROOT

    d = pd.read_csv(ROOT / "reports" / "m9_maps.csv")
    fig, axes = plt.subplots(1, 2, figsize=(W, H), dpi=100)
    fig.patch.set_alpha(0)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.86, bottom=0.04, wspace=0.06)
    for ax, (a, b, title, key) in zip(
        axes,
        [
            ("pc1", "pc2", "PCA: the largest spreads", "pca"),
            ("umap1", "umap2", "UMAP: neighbours kept together", "umap"),
        ],
    ):
        ax.patch.set_alpha(0)
        _bare(ax)
        no, yes = d[d["outcome"] == 0], d[d["outcome"] == 1]
        ax.scatter(no[a], no[b], s=26, color=GREEN, alpha=0.55, linewidths=0)
        ax.scatter(yes[a], yes[b], s=26, color=WARM, alpha=0.7, linewidths=0)
        ax.set_title(title, fontsize=21, fontweight="bold", loc="left", pad=8)
        ax.text(
            0.0,
            -0.02,
            f"neighbours kept: {N['m']['m9']['trust'][key]:.2f} of 1",
            transform=ax.transAxes,
            fontsize=16,
            color=MUTED,
            va="top",
        )
    fig.text(0.02, 0.93, "", fontsize=1)
    return fig


VISUALS = {
    "s1": s1_meter,
    "s2": s2_people,
    "s3": s3_lucky,
    "s4": s4_missing,
    "s5": s5_hundred,
    "s6": s6_drivers,
    "s7": s7_contest,
    "s8": s8_cutoffs,
    "s9": s9_age,
    "s10": s10_sure,
    "s11": s11_shift,
    "a1": a1_drivers,
    "a2": a2_maps,
}


def render_all(out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for key, fn in VISUALS.items():
        fig = fn()
        p = out_dir / f"{key}.png"
        fig.savefig(p, dpi=200, transparent=True, bbox_inches=None if key != "a2" else "tight")
        plt.close(fig)
        paths[key] = p
    return paths


if __name__ == "__main__":
    from pathlib import Path

    print(render_all(Path("/tmp/deck_vis")))
