"""Figures of the revised paper (plain matplotlib). Panels are those of the supplement's figures_main.py, regrouped; the
data files are unchanged and nothing is recomputed.

  fig_waterfill.pdf  schematic of water-filling with the one-sided constant of Theorem 1 (no data)
  fig_evidence.pdf   body figure 'The calculus on real scores': (a) coverage under injected drift, observed and predicted
                     (results/stated/inject_posthoc.csv, inject_windows_posthoc.csv); (b) the margin a window needs on
                     pasts resampled from real weeks, and the certified margin (results/calendar/pasts_curve_posthoc.csv);
                     (c) share of such pasts below 0.8 by the true drift (pasts_rules_posthoc.csv); (d) the stated-drift
                     run by quarter (results/confirm4/season_posthoc.csv)
  fig_readings.pdf   appendix figure 'Further readings': (a) measured distance profile (results/stated/dev_profile.csv);
                     (b) after a break (step_posthoc.csv, step_windows_posthoc.csv); (c) coverage by day of the week
                     (results/calendar/weekday_posthoc.csv); (d) windows at the certificate's level (windows_posthoc.csv)

    python figures_revision.py <supplement results dir> [output dir]
"""
import csv, math, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans", "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "axes.spines.top": False, "axes.spines.right": False, "xtick.direction": "out", "ytick.direction": "out",
                     "pdf.fonttype": 42, "legend.frameon": False})
RED, BLUE, GREEN, DARK, LIGHT, GREYTEXT = "#D55E00", "#0072B2", "#009E73", "#3A3A3A", "#9A9A9A", "#6B6B6B"
rd = lambda f: list(csv.DictReader(open(f)))
fl = lambda v: float(v) if v not in ("", "nan") else np.nan
txt = lambda col: GREYTEXT if col == LIGHT else col


def letter(ax, t, dx=-0.33):
    ax.text(dx, 1.05, t, transform=ax.transAxes, fontsize=9, fontweight="bold")


def waterfill(out, rate=1e-5, alpha=0.1, delta=0.1):
    L = math.log(1 / delta); age = np.arange(1, 6001); c = rate * age
    kap = lambda mu: min(0.5, 2 * (alpha + mu)) * L                      # Theorem 1, scores as observations
    V = lambda mu: float(np.sum(np.clip(mu - c, 0, None) ** 2))
    lo, hi = 0.0, 0.05
    for _ in range(60):
        mid = (lo + hi) / 2; lo, hi = (lo, mid) if V(mid) >= kap(mid) else (mid, hi)
    mu_star = hi; m = c <= mu_star; mus = np.linspace(0.002, 0.05, 400)
    fig, (a0, a1) = plt.subplots(1, 2, figsize=(3.25, 1.4), gridspec_kw=dict(wspace=0.62, left=0.155, right=0.985, bottom=0.27, top=0.88))
    a0.plot(age / 1000, c, color="k", lw=1); a0.axhline(mu_star, color=RED, lw=1, ls="--"); a0.fill_between(age[m] / 1000, c[m], mu_star, color=RED, alpha=0.25, lw=0)
    a0.annotate("weights\n$\\mu^*-c_k$", xy=(0.8, 0.019), xytext=(3.4, 0.013), color=RED, fontsize=7, ha="left", va="center", arrowprops=dict(arrowstyle="-", color=RED, lw=0.6))
    a0.text(0.12, mu_star + 0.005, "water level", color=RED, fontsize=7, ha="left", va="bottom"); a0.text(4.7, 0.062, "cost $c_k$", fontsize=7, ha="right", va="center")
    a0.set_xlim(0, 6); a0.set_ylim(0, 0.07); a0.set_yticks([0, 0.03, 0.06]); a0.set_xlabel("age of score (thousands)"); a0.set_ylabel("cost", labelpad=1)
    a1.plot(mus, [V(x) for x in mus], color=RED, lw=1); a1.plot(mus, [kap(x) for x in mus], color="k", lw=1); a1.axvline(mu_star, color=RED, lw=0.8, ls="--")
    a1.text(0.043, 3.75, "$V(\\mu)$", color=RED, fontsize=7, ha="right", va="center"); a1.text(0.003, 1.15, "$\\kappa^2(\\mu)$", fontsize=7, ha="left", va="center")
    a1.text(mu_star + 0.0015, 2.7, "$\\mu^*$", color=RED, fontsize=7, ha="left", va="center")
    a1.set_xlim(0, 0.05); a1.set_ylim(0, 4.2); a1.set_xticks([0, 0.02, 0.04]); a1.set_xlabel("water level $\\mu$"); a1.set_ylabel("$V$ and $\\kappa^2$")
    for ax, t in ((a0, "a"), (a1, "b")): letter(ax, t, -0.4)
    fig.savefig(os.path.join(out, "fig_waterfill.pdf")); fig.savefig(os.path.join(out, "fig_waterfill.png"), dpi=300); plt.close(fig)
    print(f"water level {mu_star:.4f}, weighted scores {int(m.sum())}")


def p_inject(a, ST):
    I = [r for r in rd(os.path.join(ST, "inject_posthoc.csv")) if r["rule"] != "window 28 + margin"] + rd(os.path.join(ST, "inject_windows_posthoc.csv")); gs = sorted({fl(r["g"]) for r in I}); xs = np.arange(len(gs))
    rules = (("window 28 + margin", BLUE, "^", "28 days", 0.716), ("drift 3e-4", RED, "o", "5 months", 0.678), ("drift 3e-5", GREEN, "v", "2 years", 0.640),
             ("all history + margin", DARK, "D", "all history", 0.602), ("split conformal", LIGHT, "s", "no margin", 0.564))
    for name, col, mk, lab, ky in rules:
        rows = [r for r in I if r["rule"] == name]; c = np.array([[fl(r["cov"]) for r in rows if fl(r["g"]) == g] for g in gs]); pr = np.array([np.nanmedian([fl(r["pred"]) for r in rows if fl(r["g"]) == g]) for g in gs])
        face = "white" if name != "drift 3e-4" else col
        a.plot(xs, pr, color=col, lw=1.0); a.errorbar(xs, np.median(c, 1), yerr=[np.median(c, 1) - c.min(1), c.max(1) - np.median(c, 1)], fmt=mk, color=col, ms=2.8, lw=0.7, mfc=face, mew=0.8)
        a.plot([0.0], [ky], mk, color=col, ms=2.8, mfc=face, mew=0.8); a.text(0.3, ky, lab, color=txt(col), fontsize=7, ha="left", va="center")
    a.plot([-0.3, 6.4], [0.8, 0.8], color="k", lw=0.5, ls=(0, (4, 3)), zorder=0); a.set_xticks(xs); a.set_xticklabels(["0", "2", "5", "10", "20", "50", "100"]); a.set_xlim(-0.3, 6.4); a.set_ylim(0.54, 0.945)
    a.set_yticks([0.6, 0.7, 0.8, 0.9]); a.set_xlabel("injected drift (% a year)"); a.set_ylabel("coverage (target 0.8)")


def p_margin(a, CA):
    P = [r for r in rd(os.path.join(CA, "pasts_curve_posthoc.csv")) if r["world"] == "weeks"]; ks = sorted({int(r["days"]) for r in P})
    col_of = lambda key, m: np.array([[fl(r[key]) for r in P if int(r["days"]) == k and fl(r["m"]) == m] for k in ks])
    need, cert, none = col_of("needed", 1.0), col_of("certified", 1.0), col_of("needed", 0.0)
    a.plot(ks, np.median(cert, 1), color=RED, lw=1.3); a.fill_between(ks, need.min(1), need.max(1), color=LIGHT, alpha=0.35, lw=0); a.plot(ks, np.median(need, 1), color="k", lw=1.1)
    a.plot(ks, np.median(none, 1), color=DARK, lw=0.9, ls=(0, (4, 2)))
    R = [r for r in rd(os.path.join(CA, "pasts_rules_posthoc.csv")) if r["world"] == "weeks"]; wf = [r for r in R if r["rule"] == "certificate" and fl(r["m"]) == 1.0]
    a.plot([np.median([fl(r["days"]) for r in wf])], [np.median([fl(r["margin"]) for r in wf])], "o", color=RED, ms=3.2, zorder=5)
    a.text(36, 0.079, "certified", color=RED, fontsize=7, ha="left", va="center")
    for ky, lab, col, ls in ((0.0205, "needed", "k", "-"), (0.0085, "no drift", DARK, (0, (4, 2)))):
        a.plot([5.7, 7.6], [ky, ky], color=col, lw=1.0, ls=ls); a.text(8.6, ky, lab, color=col, fontsize=7, ha="left", va="center")
    a.set_xscale("log"); a.set_xlim(5, 730); a.set_xticks([7, 28, 91, 365]); a.set_xticklabels(["7", "28", "91", "365"]); a.minorticks_off(); a.set_ylim(0, 0.105); a.set_yticks([0, 0.03, 0.06, 0.09])
    a.set_xlabel("window (days)"); a.set_ylabel("margin")


def p_fail(a, CA):
    R = [r for r in rd(os.path.join(CA, "pasts_rules_posthoc.csv")) if r["world"] == "weeks"]; ms = sorted({fl(r["m"]) for r in R}); floor = 0.03
    for name, col, mk, lab, ky in (("28 days, nominal level", LIGHT, "s", "no margin", 2.1), ("normal approximation", DARK, "D", "normal margin", 0.78),
                                   ("28 days, certificate's level", BLUE, "^", "28-day window", 0.29), ("certificate", RED, "o", "certificate", 0.108)):
        y = np.array([100 * np.mean([fl(r["fail"]) for r in R if r["rule"] == name and fl(r["m"]) == m]) for m in ms]); face = "white" if name != "certificate" else col
        a.plot(ms, np.maximum(y, floor), color=col, marker=mk, ms=2.6, lw=1.0, mfc=face, mew=0.8); a.plot([3.0], [ky], mk, color=col, ms=2.6, mfc=face, mew=0.8); a.text(3.5, ky, lab, color=txt(col), fontsize=7, ha="left", va="center")
    a.plot([-0.3, 8.3], [10, 10], color="k", lw=0.5, ls=(0, (4, 3)), zorder=0); a.set_yscale("log"); a.set_ylim(0.02, 160); a.set_yticks([0.1, 1, 10, 100]); a.set_yticklabels(["0.1", "1", "10", "100"]); a.minorticks_off()
    a.set_xlim(-0.3, 8.3); a.set_xticks([0, 1, 2, 4, 6, 8]); a.set_xlabel("true drift / stated drift"); a.set_ylabel("pasts below 0.8 (%)")


def p_quarters(a, R4):
    Q = rd(os.path.join(R4, "season_posthoc.csv"))
    for k in (1, 5, 9): a.axvspan(k - 0.5, k + 0.5, color=LIGHT, alpha=0.25, lw=0)
    for arm, col, mk, lab, ky in (("long window", GREEN, "v", "$3\\!\\times\\!10^{-5}$", 34.0), ("primary", RED, "o", "$3\\!\\times\\!10^{-4}$", 28.6)):
        rows = sorted([r for r in Q if r["arm"] == arm], key=lambda r: int(r["quarter"])); face = "white" if arm != "primary" else col
        a.plot([int(r["quarter"]) for r in rows], [fl(r["below"]) for r in rows], color=col, marker=mk, ms=2.8, lw=1.0, mfc=face, mew=0.8); a.plot([5.95], [ky], mk, color=col, ms=2.8, mfc=face, mew=0.8); a.text(6.4, ky, lab, color=col, fontsize=7, ha="left", va="center")
    a.plot([-0.5, 9.5], [10, 10], color="k", lw=0.5, ls=(0, (4, 3)), zorder=0)                    # delta
    a.set_xlim(-0.5, 9.5); a.set_xticks([0, 4, 8]); a.set_xticklabels(["Aug\n2012", "Aug\n2013", "Aug\n2014"], linespacing=0.9); a.set_xticks([2, 6], minor=True); a.set_ylim(0, 37); a.set_yticks([0, 10, 20, 30])
    a.set_xlabel("quarter beginning"); a.set_ylabel("series below 0.8 (%)")


def p_profile(a, ST):
    P = [r for r in rd(os.path.join(ST, "dev_profile.csv")) if r["series"].startswith("PJM")]; ref = {r["series"]: fl(r["ks"]) for r in P if int(r["lag_days"]) == 364}
    lags = sorted({int(r["lag_days"]) for r in P}); E = {k: [fl(r["ks"]) - ref[r["series"]] for r in P if int(r["lag_days"]) == k and r["series"] in ref] for k in lags}
    lo, md, hi = (np.array([f(E[k]) for k in lags]) for f in (np.min, np.median, np.max)); m = np.array(lags) / 30.4
    a.fill_between(m, lo, hi, color=LIGHT, alpha=0.3, lw=0); a.plot(m, md, color="k", lw=1.0)
    for D, col, lab, xy, ha in ((3e-4, RED, "states\n$3\\!\\times\\!10^{-4}$", (5.9, 0.063), "left"), (3e-5, GREEN, "states $3\\!\\times\\!10^{-5}$", (24, -0.0095), "right")):
        w = {3e-4: 154, 3e-5: 667}[D]; a.plot([0, w / 30.4], [0, D * w], color=col, lw=1.3); a.text(*xy, lab, color=col, fontsize=7, ha=ha, va="center", linespacing=0.95)
    a.text(24, 0.077, "measured", fontsize=7, ha="right", va="center"); a.axhline(0, color="k", lw=0.5, ls=(0, (4, 3)), zorder=0)
    a.set_xlim(0, 24); a.set_xticks([0, 6, 12, 18, 24]); a.set_ylim(-0.016, 0.083); a.set_yticks([0, 0.03, 0.06]); a.set_xlabel("how far back (months)"); a.set_ylabel("distance from today")


def p_step(a, ST):
    T = [r for r in rd(os.path.join(ST, "step_posthoc.csv")) if r["rule"] != "window 28 + margin"] + rd(os.path.join(ST, "step_windows_posthoc.csv"))
    for name, col, mk, lab, xy in (("all history + margin", DARK, "D", "all history", (250, 0.768)), ("drift 3e-4", RED, "o", "5 months", (150, 0.853)), ("window 28 + margin", BLUE, "^", "28 days", (95, 0.93))):
        rows = sorted([r for r in T if r["rule"] == name], key=lambda r: fl(r["bin"])); b = np.array([fl(r["bin"]) for r in rows]) + 5; c = np.array([fl(r["cov"]) for r in rows]); pr = np.array([fl(r["pred"]) for r in rows])
        a.plot(b, pr, color=col, lw=1.0); k = np.arange(0, len(b), 3); a.plot(b[k], c[k], mk, color=col, ms=2.6, mfc="white" if name != "drift 3e-4" else col, mew=0.8); a.text(*xy, lab, color=col, fontsize=7, ha="left", va="center")
    a.plot([-30, 420], [0.8, 0.8], color="k", lw=0.5, ls=(0, (4, 3)), zorder=0); a.set_xlim(-30, 420); a.set_xticks([0, 100, 200, 300, 400]); a.set_ylim(0.74, 0.94); a.set_yticks([0.75, 0.8, 0.85, 0.9])
    a.set_xlabel("days since a 20% jump"); a.set_ylabel("coverage")


def p_weekday(a, CA):
    Wd = rd(os.path.join(CA, "weekday_posthoc.csv")); days = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
    for run, col, mk, lab, xy, dx, lohi in ((3, DARK, "s", "regional series", (4.3, 0.952), -0.13, (0, 100)), (4, RED, "o", "client series", (3.0, 0.823), 0.13, (10, 90))):
        c = np.array([[fl(r["cov"]) for r in Wd if int(r["run"]) == run and r["method"] == "rule" and fl(r["alpha"]) == 0.2 and r["weekday"] == d and int(r["days"]) >= 30] for d in days], dtype=object)
        md = np.array([np.median(x) for x in c]); lo = np.array([np.percentile(x, lohi[0]) for x in c]); hi = np.array([np.percentile(x, lohi[1]) for x in c]); x = np.arange(7) + dx
        a.errorbar(x, md, yerr=[md - lo, hi - md], fmt=mk, color=col, ms=2.8, lw=0.7, mfc="white" if run == 3 else col, mew=0.8); a.plot(x, md, color=col, lw=0.8); a.text(*xy, lab, color=col, fontsize=7, ha="center", va="center")
    a.plot([-0.5, 6.5], [0.8, 0.8], color="k", lw=0.5, ls=(0, (4, 3)), zorder=0); a.set_xlim(-0.5, 6.5); a.set_xticks(range(7)); a.set_xticklabels(["M", "T", "W", "T", "F", "S", "S"]); a.set_ylim(0.785, 0.965)
    a.set_yticks([0.8, 0.85, 0.9, 0.95]); a.set_xlabel("day of the week"); a.set_ylabel("coverage")


def p_windows(a, CA):
    Wn = {r["rule"]: r for r in rd(os.path.join(CA, "windows_posthoc.csv"))}; keys = ("w7", "w14", "w28", "w56", "w91", "w182", "w365", "wall"); x = np.arange(len(keys))
    for key, col, lab, xy in (("below_085", LIGHT, "below 0.85", (5.5, 19.7)), ("below_08", BLUE, "below 0.8", (5.6, 6.4))):
        a.plot(x, [fl(Wn[k][key]) for k in keys], color=col, marker="^", ms=2.6, lw=1.0, mfc="white", mew=0.8); a.text(*xy, lab, color=txt(col), fontsize=7, ha="center", va="center")
        a.plot([5.07], [fl(Wn["cert"][key])], "o", color=RED, ms=3.0, zorder=5); a.plot([6.6], [fl(Wn["two_year"][key])], "v", color=GREEN, ms=3.0, mfc="white", mew=0.8, zorder=5)
    a.set_xlim(-0.4, 7.4); a.set_xticks(x); a.set_xticklabels(["1", "2", "4", "8", "13", "26", "52", "all"]); a.set_ylim(-0.8, 21.5); a.set_yticks([0, 5, 10, 15, 20]); a.set_xlabel("window (weeks)"); a.set_ylabel("quarters (%)")


def four(out, name, panels, ratios):
    fig, ax = plt.subplots(1, 4, figsize=(6.75, 1.85), gridspec_kw=dict(wspace=0.52, left=0.076, right=0.99, bottom=0.285, top=0.9, width_ratios=ratios))
    for a, (f, arg), t in zip(ax, panels, "abcd"):
        f(a, arg); letter(a, t)
    fig.savefig(os.path.join(out, name + ".pdf")); fig.savefig(os.path.join(out, name + ".png"), dpi=300); plt.close(fig)


if __name__ == "__main__":
    res = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "."
    ST, CA, R4 = (os.path.join(res, d) for d in ("stated", "calendar", "confirm4")); os.makedirs(out, exist_ok=True)
    waterfill(out)
    four(out, "fig_evidence", ((p_inject, ST), (p_margin, CA), (p_fail, CA), (p_quarters, R4)), [1.26, 1.03, 1.03, 1.10])
    four(out, "fig_readings", ((p_profile, ST), (p_step, ST), (p_weekday, CA), (p_windows, CA)), [1.0, 1.0, 1.05, 1.05])
