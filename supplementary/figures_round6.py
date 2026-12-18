"""The paper's three one-column figures (3.25 in wide). Plain matplotlib.
  fig_teaser.pdf   real data, Run S (fixed in advance; results/confirm4): mean coverage of each 90-day quarter of each of the
                   168 qualifying electricity series, under split conformal at the nominal level 0.8 and under the certificate
  fig_past.pdf     real data: what past each rule selected for one prediction on an electricity series (weight on each past
                   day; split conformal, NexCP, HopCPT, DistMatch, the certificate and the certificate given the state), from
                   the outputs of past_selected.py (results_revision/past_selected)
  fig_condcov.pdf  simulation (results/synthetic_validity_raw.csv: 500 pasts per scenario and rule, Gaussian scores, 100
                   periods of 1000, alpha = delta = 0.1; no drift, steady drift of 0.005 sd per period, and a mean that oscillates
                   as 0.25 sin(2 pi j / 20) and is rising at the target), nine rules: 5th-95th percentile bars, medians, and
                   the share of pasts below 0.9 in per cent (bold when above delta beyond the noise of 500 pasts)
Usage: python figures_round6.py SUPPLEMENT_RESULTS OUT [PAST_SELECTED_DIR]
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
GREY, GREY_DARK, BLUE, ORANGE, ORANGE_TEXT, META = "#9A9A9A", "#4D4D4D", "#3B75AF", "#E66100", "#B34700", "#6B6B6B"
TARGET, DELTA = 0.9, 0.1
RULES = [("Split", "Split conformal", GREY), ("NexCP", "NexCP", GREY), ("ACI", "ACI", GREY), ("Lepski window", "Lepski window", GREY),
         ("Window(5)", "Window (5)", GREY), ("PAC split", "PAC split", BLUE), ("PAC window(5)", "PAC window (5)", BLUE),
         ("WF (oracle costs)", "WF, true costs", ORANGE), ("SD-WF (M=2)", "SD-WF, learned", ORANGE)]


def style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "legend.fontsize": 7.5, "xtick.labelsize": 7,
                         "ytick.labelsize": 7, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
                         "xtick.direction": "out", "ytick.direction": "out", "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                         "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.dpi": 400, "savefig.bbox": "tight", "axes.titlelocation": "left"})


def quarters(res):
    """Run S (fixed in advance): mean coverage of each 90-day quarter of each qualifying series, on its certified days, under
    split conformal at the nominal level 0.8 and under the certificate."""
    import glob
    P = pd.concat([pd.read_csv(f, usecols=["column", "day", "cert_primary", "cov_primary", "split_0.2"])
                   for f in sorted(glob.glob(os.path.join(res, "confirm4", "daily_col*.csv.gz")))], ignore_index=True)
    P["cert_primary"] = P["cert_primary"].astype(str) == "True"
    n = P.groupby("column")["cert_primary"].sum()
    c = P[P["column"].isin(n[n >= 90].index) & P["cert_primary"]].copy()
    c["q"] = (c["day"] - 180) // 90
    g = c.groupby(["column", "q"]).agg(n=("cov_primary", "size"), cert=("cov_primary", "mean"), split=("split_0.2", "mean"))
    return g[g["n"] >= 45]


def fig_teaser(g, target=0.8):
    split, cert = g["split"].to_numpy(), g["cert"].to_numpy()
    fig, ax = plt.subplots(figsize=(3.25, 1.4))
    lo = 0.6
    bins = np.arange(lo, 1.0001, 0.0125)
    cs, _ = np.histogram(np.clip(split, lo, None), bins)
    cc, _ = np.histogram(np.clip(cert, lo, None), bins)
    left, width = bins[:-1], np.diff(bins)
    short = left + width / 2 < target
    ax.bar(left[~short], cs[~short], width[~short], align="edge", color="#C9C9C9", edgecolor="white", linewidth=0.3, zorder=2)
    ax.bar(left[short], cs[short], width[short], align="edge", color="#C9C9C9", edgecolor=GREY_DARK, linewidth=0.3, hatch="//////", zorder=2)
    ax.bar(left, cc, width, align="edge", color=ORANGE, edgecolor="white", linewidth=0.3, alpha=0.85, zorder=3)
    top = max(cs.max(), cc.max())
    ax.axvline(target, ymax=0.86, color="black", linestyle=(0, (3, 2)), linewidth=0.8, zorder=4)
    ax.text(target, top * 1.62, "promised", ha="center", va="top", fontsize=7.5, color="black",
            bbox=dict(facecolor="white", edgecolor="none", pad=0.6), zorder=5)
    ax.text(target - 0.012, top * 1.36, f"split conformal: {split.mean():.2f} on average,\n{100 * np.mean(split < target - 0.05):.0f}% of quarters below {target - 0.05:.2f}",
            ha="right", va="top", fontsize=7.5, color=GREY_DARK, linespacing=1.15)
    ax.text(1.0, top * 1.36, f"certified (ours):\n{100 * np.mean(cert < target):.1f}% below {target:.1f}", ha="right", va="top", fontsize=7.5,
            color=ORANGE_TEXT, linespacing=1.15)
    ax.set_xlim(lo - 0.004, 1.003)
    ax.set_ylim(0, top * 1.65)
    ax.set_xticks([0.6, 0.7, 0.8, 0.9, 1.0])
    ax.set_xticklabels(["$\\leq$0.6", "0.7", "0.8", "0.9", "1.0"])
    ax.set_xlabel("coverage in a quarter of one series")
    ax.spines["left"].set_visible(False)
    ax.set_yticks([])
    return fig


def fig_past(past_dir):
    """What past each rule selected for one prediction on a real series: the weight on each past day (the day's 24 scores
    summed), each rule scaled to its largest daily weight, and the effective number of scores, 1 / sum of squared weight
    shares per score (a unit every rule shares; summing a day's scores first would overstate rules that pick scores within days). Reads past_selected.csv and past_selected.json, written by past_selected.py (which says how each rule was run)."""
    import json
    t = pd.read_csv(os.path.join(past_dir, "past_selected.csv")); m = json.load(open(os.path.join(past_dir, "past_selected.json")))
    k = t.days_back.to_numpy(); H = int(k.max()); Kp = int(m["pooled"]["window_days"])
    rules = [("split", "split conformal: every past day, equally", GREY),
             ("nexcp", "NexCP: the last 20 days, fading", GREY),
             ("hopcpt", "HopCPT: scores whose context resembles today's", GREY),
             ("distmatch", "DistMatch: windows whose distribution matches", GREY),
             ("ours", "ours", ORANGE),
             ("ours_state", "ours, given the state: past days in the same state", ORANGE)]
    fig, axes = plt.subplots(len(rules), 1, figsize=(3.25, 2.3), sharex=True,
                             gridspec_kw=dict(hspace=1.15, left=0.03, right=0.97, top=0.89, bottom=0.16))
    for ax, (key, name, col) in zip(axes, rules):
        w = t[key].to_numpy()
        ax.fill_between(k, 0, w / w.max(), color=col, alpha=0.95 if col == ORANGE else 0.7, linewidth=0, step="mid")
        ax.set_ylim(0, 1.0); ax.set_xlim(H + 0.5, 0.5); ax.set_yticks([])
        for sp in ("left", "top", "right"):
            ax.spines[sp].set_visible(False)
        ax.spines["bottom"].set_visible(ax is axes[-1])
        tc = ORANGE_TEXT if col == ORANGE else "black"
        ax.text(0.0, 1.1, name, transform=ax.transAxes, ha="left", va="bottom", fontsize=7, color=tc)
        ax.text(1.0, 1.1, f"{m['per_score'][key]['effective_scores']:,.0f}", transform=ax.transAxes, ha="right", va="bottom", fontsize=7,
                color=tc, fontweight="bold" if col == ORANGE else "normal")
        ax.tick_params(axis="x", length=0 if ax is not axes[-1] else 3)
    axes[0].text(1.0, 2.05, "effective scores", transform=axes[0].transAxes, ha="right", va="bottom", fontsize=7, color=META)
    axes[-1].set_xticks([H, Kp, 1])
    labels = axes[-1].set_xticklabels([f"{H} days ago", f"{Kp} days", "yesterday"])
    labels[0].set_ha("left"); labels[-1].set_ha("right")
    axes[-1].set_xlabel("day before the prediction")
    return fig, m


def fig_condcov(d):
    worlds = (("stationary", "No drift", "a"), ("steady", "Steady drift", "b"), ("oscillating", "Oscillation", "c"))
    fig, axes = plt.subplots(1, 3, figsize=(3.25, 1.8), sharey=True, gridspec_kw=dict(wspace=0.09, left=0.315, right=0.995, top=0.885, bottom=0.19))
    n, xmax = len(RULES), 1.0
    for ax, (sc, title, letter) in zip(axes, worlds):
        g = d[d.scenario == sc]
        ax.axvline(TARGET, color="black", linestyle=(0, (3, 2)), linewidth=0.7, zorder=1)
        for i, (key, _, col) in enumerate(RULES):
            c = g[g.method == key].cond_cov.to_numpy()
            y = n - 1 - i
            ax.hlines(y, c.min(), c.max(), color=col, linewidth=0.7, zorder=2)
            ax.hlines(y, np.quantile(c, 0.05), np.quantile(c, 0.95), color=col, linewidth=3.0, zorder=3)
            ax.plot([np.median(c)], [y], marker="|", color="black", markersize=5.5, markeredgewidth=0.9, zorder=4)
            fail = np.mean(c < TARGET)
            over = fail > DELTA + 1.645 * np.sqrt(DELTA * (1 - DELTA) / len(c))        # above delta beyond the noise of 500 pasts
            ax.text(xmax - 0.002, y, f"{100 * fail:.0f}", ha="right", va="center", fontsize=7, color="black" if over else META,
                    fontweight="bold" if over else "normal")
        ax.text(xmax - 0.002, n - 0.3, "fail, %", ha="right", va="bottom", fontsize=7, color=META)
        ax.set_xlim(0.832, xmax)
        ax.set_ylim(-0.6, n + 0.55)
        ax.set_xticks([0.85, 0.90, 0.95])
        ax.set_xticklabels(["0.85", "0.9", "0.95"])
        ax.set_title(title, pad=3, fontsize=7)
        ax.text(-0.02, 1.02, letter, transform=ax.transAxes, fontsize=9, fontweight="bold", ha="right", va="bottom")
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(range(n))
    axes[0].set_yticklabels([lab for _, lab, _ in RULES][::-1])
    for t, (_, _, col) in zip(axes[0].get_yticklabels(), RULES[::-1]):
        t.set_color(ORANGE_TEXT if col == ORANGE else "black")
    fig.supxlabel("coverage of the next period, given the past", fontsize=8, x=0.655, y=0.0)
    return fig


if __name__ == "__main__":
    res, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    style()
    d = pd.read_csv(os.path.join(res, "synthetic_validity_raw.csv"))
    for name, fig in (("fig_teaser.pdf", fig_teaser(quarters(res))), ("fig_condcov.pdf", fig_condcov(d)),
                      ("fig_past.pdf", fig_past(sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "results_revision", "past_selected"))[0])):
        fig.savefig(os.path.join(out, name))
        plt.close(fig)
