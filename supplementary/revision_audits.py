"""Revision analysis 2: audits computed from the supplement's own result files (nothing is re-run).

(1) Third run (drift learned): the rate SD-WF+ selected on each certified day, backed out as (water level) / (days
    weighted), against the measured profile of the same series (results/stated/dev_profile.csv: Kolmogorov distance
    between two 28-day blocks by lag; its value at 364 days is the floor). Writes revision_rates_vs_profile.csv and the
    paper's table body tab_rates_body.tex.
(2) Fourth run (drift stated): which quarters fall below 0.8, how they cluster by series and by calendar quarter, and
    95 % intervals from resampling whole series (20,000 draws). Writes revision_quarters.csv.
(3) What certifying T days at once costs: the stated-drift menu (days of 24 scores, alpha = 0.2, phi = 2, a budget that
    holds day by day) at confidence delta / T. Writes revision_many_targets.csv.

    python revision_audits.py <supplement results dir> [output dir]
"""
import csv, glob, math, os, sys
import numpy as np
import pandas as pd

ZONES = [("AEP", "AEP"), ("COMED", "ComEd"), ("DAYTON", "Dayton"), ("DEOK", "Duke OH/KY"), ("DOM", "Dominion"),
         ("DUQ", "Duquesne"), ("FE", "FirstEnergy"), ("PJME", "PJM East"), ("PJMW", "PJM West")]


def learned_rates(res, out):
    prof = pd.read_csv(os.path.join(res, "stated", "dev_profile.csv")); rows = []
    for z, label in ZONES:
        d = pd.read_csv(os.path.join(res, "confirm3", f"daily_{z}_alpha0.2.csv")); m = d[d["method"].str.startswith("SD-WF+")]
        c = m[np.isfinite(m["width"]) & m["mu"].notna() & (m["active"] > 0)]
        rate = (c["mu"] / c["active"]).median(); mu = c["mu"].median(); days = c["active"].median()
        p = prof[prof.series == "PJM " + z].set_index("lag_days")["ks"]; floor = p[364]
        lags = np.array([l for l in p.index if l <= days]); w = np.clip(mu - lags * rate, 0, None)
        excess = np.clip(p[lags].to_numpy() - floor, 0, None)
        rows.append(dict(series=label, certified_days=len(c), days_weighted=days, rate_per_day=rate, water_level=mu, label_allowance=c["tau"].median(),
                         cost_28=28 * rate, measured_28=p[28] - floor, cost_140=140 * rate, measured_140=p[140] - floor,
                         wmean_cost=float((w * lags * rate).sum() / w.sum()), wmean_measured=float((w * excess).sum() / w.sum())))
    T = pd.DataFrame(rows); T.to_csv(os.path.join(out, "revision_rates_vs_profile.csv"), index=False)
    b = lambda x, above: ("\\textbf{%.3f}" % x) if above else (("$-%.3f$" % -x) if x < 0 else "%.3f" % x)
    with open(os.path.join(out, "tab_rates_body.tex"), "w") as f:
        for r in rows:
            f.write("%s & %d & %.1f & %.3f & %s & %.3f & %s & %.3f \\\\\n" % (
                r["series"], r["days_weighted"], 1e4 * r["rate_per_day"], r["cost_28"], b(r["measured_28"], r["measured_28"] > r["cost_28"]),
                r["wmean_cost"], b(r["wmean_measured"], r["wmean_measured"] > r["wmean_cost"]), r["label_allowance"]))
    pd.set_option("display.width", 250); print(T.round(5).to_string(index=False))
    print("rate range (1e-4 a day): %.2f to %.2f; days weighted %d to %d" % (1e4 * T.rate_per_day.min(), 1e4 * T.rate_per_day.max(), T.days_weighted.min(), T.days_weighted.max()))
    print("measured above cost at 28 days on %d of %d series; in the weighted mean on %d: %s" % (
        (T.measured_28 > T.cost_28).sum(), len(T), (T.wmean_measured > T.wmean_cost).sum(),
        {r.series: round(r.wmean_measured - r.wmean_cost, 4) for r in T.itertuples() if r.wmean_measured > r.wmean_cost}))


def quarters(res, out):
    qrows, crow = [], []
    for f in sorted(glob.glob(os.path.join(res, "confirm4", "daily_col*.csv.gz"))):
        d = pd.read_csv(f).sort_values("day").reset_index(drop=True); col = int(d["column"].iloc[0]); d["q"] = np.arange(len(d)) // 90
        crow.append(dict(column=col, n_primary=int(d["cert_primary"].sum()), n_long=int(d["cert_long window"].sum())))
        for arm in ("primary", "long window"):
            for q, g in d.groupby("q"):
                cg = g["cert_" + arm].astype(bool)
                if cg.sum() >= 45: qrows.append(dict(column=col, arm=arm, quarter=int(q), coverage=g.loc[cg, "cov_" + arm].mean()))
    C, Q = pd.DataFrame(crow), pd.DataFrame(qrows); Q["low"] = Q["coverage"] < 0.8
    qual = sorted(set(C[C.n_primary >= 90].column) & set(C[C.n_long >= 90].column)); Q = Q[Q.column.isin(qual)]
    Q.to_csv(os.path.join(out, "revision_quarters.csv"), index=False)
    rng = np.random.default_rng(7); stats = {}
    for arm in ("primary", "long window"):
        A = Q[Q.arm == arm]; low = A[A.low]
        per = A.groupby("column")["low"].agg(["sum", "count"]).reindex(qual).fillna(0).to_numpy(); stats[arm] = per
        byq = 100 * A.groupby("quarter")["low"].mean()
        print(f"{arm}: {int(A.low.sum())} of {len(A)} quarters below 0.8 ({100 * A.low.mean():.2f} %), in {low.column.nunique()} of {len(qual)} series; "
              f"by quarter index {low.groupby('quarter').size().to_dict()}; share of series by calendar quarter {byq.round(1).tolist()} (max {byq.max():.1f}, above 10 % in {(byq > 10).sum()})")
    bp, bl = [], []
    for _ in range(20000):
        i = rng.integers(0, len(qual), len(qual))
        bp.append(100 * stats["primary"][i, 0].sum() / stats["primary"][i, 1].sum()); bl.append(100 * stats["long window"][i, 0].sum() / stats["long window"][i, 1].sum())
    ci = lambda x: (round(float(np.percentile(x, 2.5)), 2), round(float(np.percentile(x, 97.5)), 2))
    print("resampling series, 95 % intervals: primary", ci(bp), "long window", ci(bl), "difference", ci(np.array(bl) - np.array(bp)))


def many_targets(out, b=24, alpha=0.2, phi=2.0, hist=3650):
    def menu(Delta, delta):
        Lg = math.log(1 / delta); k = np.arange(1, hist + 1)
        need = lambda mu: min(b * min(0.5, 2 * (alpha + mu)) * Lg, 2 * (alpha + mu) * (phi + mu * b / 3) * Lg)
        f = lambda mu: b * np.sum(np.clip(mu - k * Delta, 0, None) ** 2) - need(mu)
        lo, hi = 0.0, alpha / 2
        if f(hi) < 0: return None, None
        for _ in range(80):
            mid = (lo + hi) / 2; lo, hi = (lo, mid) if f(mid) >= 0 else (mid, hi)
        return round(hi, 4), int((hi - k * Delta > 0).sum())
    rows = [dict(targets=T, stated_drift=D, water_level=menu(D, 0.1 / T)[0], days=menu(D, 0.1 / T)[1]) for T in (1, 90, 365) for D in (3e-5, 1e-4, 3e-4)]
    with open(os.path.join(out, "revision_many_targets.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows: print(r)


if __name__ == "__main__":
    res = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "."
    os.makedirs(out, exist_ok=True); learned_rates(res, out); quarters(res, out); many_targets(out)
