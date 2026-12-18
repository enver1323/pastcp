"""Audit of the target's own displacement: coverage given the past, on the certified periods of the two runs.

A period's coverage X_t (the share of its scores below the threshold set the period before) has conditional mean
G_{t-1}(q_t), the coverage given the past. For any set B of periods chosen from what was known at the end of the
previous period, the mean of X_t over B therefore estimates, without bias, the mean of the coverage given the past
over B. This script computes that mean for a fixed family of such sets ("states"), on the certified periods of
Run S (stated drift, 168 client series) and Run L (learned drift, regional series), at level 0.8.

States: the previous period's coverage below 0.8 or not; the mean coverage of the previous three periods in four
bins; and the place of the period in its cycle (day of the week up to a relabelling).

Usage: python revision_target_audit.py <supplement results dir> [out dir]
Computed after both runs, on files already in the supplement; no part of any protocol.
"""
import glob
import os
import sys

import numpy as np
import pandas as pd

RES = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else "."
os.makedirs(OUT, exist_ok=True)
LEVEL = 0.8
rng = np.random.default_rng(20261215)


def add_states(d):
    """d: one series, certified periods, columns day, cov (sorted by day). Adds the states."""
    d = d.sort_values("day").copy()
    prev = d.set_index("day")["cov"]
    d["prev1"] = d["day"].map(lambda t: prev.get(t - 1, np.nan))
    p3 = [d["day"].map(lambda t, j=j: prev.get(t - j, np.nan)) for j in (1, 2, 3)]
    d["prev3"] = pd.concat(p3, axis=1).mean(axis=1, skipna=False)
    d["cycle"] = (d["day"] % 7).astype(int)
    return d


def load_run_s():
    rows = []
    for f in sorted(glob.glob(os.path.join(RES, "confirm4", "daily_col*.csv.gz"))):
        d = pd.read_csv(f, usecols=["column", "day", "cert_primary", "cov_primary"])
        d = d[d["cert_primary"].astype(str) == "True"]
        if len(d) < 90:  # the run's qualifying rule: at least 90 certified days
            continue
        d = d.rename(columns={"column": "series", "cov_primary": "cov"})[["series", "day", "cov"]]
        rows.append(add_states(d))
    return pd.concat(rows, ignore_index=True)


def load_run_l():
    rows = []
    for f in sorted(glob.glob(os.path.join(RES, "confirm3", "daily_*_alpha0.2.csv"))):
        d = pd.read_csv(f)
        d = d[d["method"].str.startswith("SD-WF+")]
        w = pd.to_numeric(d["width"], errors="coerce")
        d = d[np.isfinite(w)]
        if len(d) == 0:
            continue
        d = d.rename(columns={"dataset": "series"})[["series", "day", "cov"]]
        rows.append(add_states(d))
    return pd.concat(rows, ignore_index=True)


def state_table(df, run):
    out = []
    fam = {
        "all certified periods": df["cov"].notna(),
        "previous period below 0.8": df["prev1"] < LEVEL - 1e-9,
        "previous period at or above 0.8": df["prev1"] >= LEVEL - 1e-9,
        "previous 3 periods: mean < 0.8": df["prev3"] < 0.8,
        "previous 3 periods: mean 0.8-0.85": (df["prev3"] >= 0.8) & (df["prev3"] < 0.85),
        "previous 3 periods: mean 0.85-0.9": (df["prev3"] >= 0.85) & (df["prev3"] < 0.9),
        "previous 3 periods: mean >= 0.9": df["prev3"] >= 0.9,
    }
    for c in range(7):
        fam[f"cycle position {c}"] = df["cycle"] == c
    series = df["series"].unique()
    by_series = {s: df.index[df["series"] == s].to_numpy() for s in series}
    for name, mask in fam.items():
        m = mask.to_numpy()
        n = int(m.sum())
        mean = float(df.loc[m, "cov"].mean()) if n else np.nan
        # series bootstrap of the pooled mean (whole series resampled)
        draws = []
        for _ in range(2000):
            pick = rng.choice(series, size=len(series), replace=True)
            idx = np.concatenate([by_series[s] for s in pick])
            sel = idx[m[idx]]
            draws.append(df["cov"].to_numpy()[sel].mean() if len(sel) else np.nan)
        lo, hi = np.nanpercentile(draws, [2.5, 97.5])
        out.append(dict(run=run, state=name, periods=n, share_of_periods=n / len(df),
                        mean_coverage=mean, ci_low=lo, ci_high=hi))
    return pd.DataFrame(out)


def per_series_after_low(df, run, min_n=20, n_perm=500):
    """Per series: mean coverage on periods after a period below 0.8; share of series below 0.8,
    against the share that shuffling the flag within each series (no state effect) gives."""
    res = []
    for s, d in df.groupby("series"):
        d = d.dropna(subset=["prev1"])
        flag = (d["prev1"] < LEVEL - 1e-9).to_numpy()
        if flag.sum() < min_n:
            continue
        res.append((s, d["cov"].to_numpy(), flag))
    after = [cov[f] for _, cov, f in res]
    means = np.array([a.mean() for a in after])
    obs = np.mean(means < LEVEL)
    perm = []
    for _ in range(n_perm):
        perm.append(np.mean([rng.permutation(cov)[: f.sum()].mean() < LEVEL for _, cov, f in res]))
    # Homogeneous effect: every series has the pooled mean after a low period; sampling noise only.
    pooled = np.concatenate(after).mean()
    homo = []
    for _ in range(n_perm):
        homo.append(np.mean([rng.choice(a - a.mean() + pooled, size=len(a), replace=True).mean() < LEVEL
                             for a in after]))
    gap = np.array([cov[f].mean() - cov[~f].mean() for _, cov, f in res])
    short = LEVEL - means[means < LEVEL]
    return dict(run=run, series_with_enough=len(res), series_below_08_after_low=int((means < LEVEL).sum()),
                share_below_08_after_low=obs,
                share_below_08_if_no_effect=float(np.mean(perm)),
                share_below_08_if_same_effect_everywhere=float(np.mean(homo)),
                median_drop_after_low=float(np.median(gap)),
                drop_q10=float(np.quantile(gap, 0.1)), drop_q90=float(np.quantile(gap, 0.9)),
                shortfall_median=float(np.median(short)) if len(short) else 0.0,
                shortfall_max=float(short.max()) if len(short) else 0.0,
                periods_after_low_per_series_median=float(np.median([len(a) for a in after])))


def write_table(t, path):
    """LaTeX rows for the paper's table: states before the period, both runs side by side."""
    rows = [("all certified periods", "all certified periods"),
            ("previous period below 0.8", "previous period below $0.8$"),
            ("previous period at or above 0.8", "previous period at or above $0.8$"),
            ("previous 3 periods: mean < 0.8", "previous three: mean below $0.8$"),
            ("previous 3 periods: mean 0.8-0.85", "previous three: mean $0.80$--$0.85$"),
            ("previous 3 periods: mean 0.85-0.9", "previous three: mean $0.85$--$0.90$"),
            ("previous 3 periods: mean >= 0.9", "previous three: mean $0.90$ or more")]
    runs = ["Run S (stated drift)", "Run L (learned drift)"]

    def cells(r):
        return (f"{100 * r.share_of_periods:.0f}\\% & {r.mean_coverage:.3f} & "
                f"{r.ci_low:.3f}--{r.ci_high:.3f}")

    lines = []
    for key, label in rows:
        parts = [cells(t[(t.run == run) & (t.state == key)].iloc[0]) for run in runs]
        lines.append(f"{label} & {parts[0]} & {parts[1]}\\\\")
    for which, fn in (("lowest", "idxmin"), ("highest", "idxmax")):
        parts = []
        for run in runs:
            c = t[(t.run == run) & t.state.str.startswith("cycle position")]
            parts.append(cells(c.loc[getattr(c.mean_coverage, fn)()]))
        lines.append(f"place in the cycle, {which} of 7 & {parts[0]} & {parts[1]}\\\\")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    runs = {"Run S (stated drift)": load_run_s(), "Run L (learned drift)": load_run_l()}
    tables, per = [], []
    for run, df in runs.items():
        print(f"{run}: {df['series'].nunique()} series, {len(df)} certified periods, "
              f"mean coverage {df['cov'].mean():.4f}")
        t = state_table(df, run)
        tables.append(t)
        print(t.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
        p = per_series_after_low(df, run)
        per.append(p)
        print(p)
        bad = t[t["mean_coverage"] < LEVEL]
        print("states with mean coverage given the past below 0.8:",
              "none" if bad.empty else ", ".join(bad["state"]))
        print()
    allt = pd.concat(tables)
    allt.to_csv(os.path.join(OUT, "revision_target_states.csv"), index=False)
    write_table(allt, os.path.join(OUT, "tab_target_body.tex"))
    pd.DataFrame(per).to_csv(os.path.join(OUT, "revision_target_per_series.csv"), index=False)
