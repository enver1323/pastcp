"""Run S, computed after the run: two online conformal baselines on the same series, days and quarters (rows added to the
body's table of the two runs), and a benchmark for how far quarters spread when nothing changes over time.

ACI    as in the third run (confirmation3.online_thresholds): step 0.005, the quantile of the 28 days of scores before each
       hour, updated every hour; a working level at or below zero gives an infinite threshold.
ACI, day ahead: the same rule when the threshold must be fixed before the day, as the certificate's is: one threshold a day,
       the quantile of the 28 days before at the working level, and the day's 24 updates applied together at its end.
NexCP  as in the paper's runs on real data (whatpast_experiments.nexcp_obs): weights 0.99^age per score over the last 20 days,
       with the unit point mass at infinity; one threshold a day.
Each is run at the nominal level 0.8 and "at the certified level": the day's target is the certificate's level of that day
on certified days (0.8 on the others; only certified days are scored).

Quarters are those of the paper (figures_round6.quarters): series with at least 90 certified days, 90-day quarters from day
180 with at least 45 certified days, coverage averaged over the quarter's certified days.

Benchmark: each series' certified days are put in random order (200 times) and the quarters recomputed, which keeps every
day's coverage, hence all dependence within days, and removes only the order in time.

Usage: python revision_runS_online.py SUPPLEMENT_CODE ELECTRICITY_FILE SUPPLEMENT_RESULTS OUT
"""
import bisect
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

GAMMA, WINDOW, B = 0.005, 28 * 24, 24


def aci_cover(x, targets):
    """Hourly ACI on the score stream x; targets[t] is the miss level aimed at in hour t. Returns 1 where the hour is covered."""
    n = len(x); cov = np.full(n, np.nan); lev = float(targets[24]); win = sorted(x[:24].tolist())
    for t in range(24, n):
        if t > WINDOW:
            del win[bisect.bisect_left(win, x[t - WINDOW - 1])]
        if lev <= 0:
            q = np.inf
        elif lev >= 1:
            q = 0.0
        else:                                                              # numpy's default (linear) quantile at 1 - lev
            pos = (len(win) - 1) * (1 - lev); lo = int(pos); hi = min(lo + 1, len(win) - 1)
            q = win[lo] + (pos - lo) * (win[hi] - win[lo])
        err = float(x[t] > q); cov[t] = 1.0 - err; lev += GAMMA * (targets[t] - err)
        bisect.insort(win, x[t])
    return cov


def aci_day_cover(S, targets):
    """ACI with one threshold a day: S is the list of days' scores, targets[i] the miss level aimed at on day i.
    Returns each day's share of covered scores."""
    cov = np.full(len(S), np.nan); lev = float(targets[28])
    for i in range(28, len(S)):
        w = np.concatenate(S[i - 28:i])
        q = np.inf if lev <= 0 else (0.0 if lev >= 1 else float(np.quantile(w, 1 - lev)))
        miss = S[i] > q; cov[i] = 1.0 - float(miss.mean()); lev += GAMMA * float((targets[i] - miss).sum())
    return cov


if __name__ == "__main__":
    CODE, DATA, RES, OUT = sys.argv[1:5]
    sys.path.insert(0, os.path.abspath(CODE))
    import whatpast_experiments as W
    import confirmation4 as C4
    os.makedirs(OUT, exist_ok=True)
    A = pd.read_csv(DATA, header=None).to_numpy(float); total = A.sum(1)
    rows = []
    for f in sorted(glob.glob(os.path.join(RES, "confirm4", "daily_col*.csv.gz"))):
        d = pd.read_csv(f); d["cert"] = d["cert_primary"].astype(str) == "True"
        if d.cert.sum() < 90:
            continue
        col = int(d.column.iloc[0]); S = C4.scores(A, total, col); x = np.concatenate(S)
        # ACI's check against numpy on the first days, then the two runs
        day_target = np.full(len(S), 0.2); day_target[d.day.to_numpy()[d.cert.to_numpy()]] = 1 - d.level_primary.to_numpy(float)[d.cert.to_numpy()]
        c_nom = aci_cover(x, np.full(len(x), 0.2)).reshape(len(S), B).mean(1)
        c_up = aci_cover(x, np.repeat(day_target, B)).reshape(len(S), B).mean(1)
        d_nom = aci_day_cover(S, np.full(len(S), 0.2)); d_up = aci_day_cover(S, day_target)
        for i, cert in zip(d.day.to_numpy(), d.cert.to_numpy()):
            if not cert:
                continue
            past = S[:i]
            n_nom = float(np.mean(S[i] <= W.nexcp_obs(past, 0.2))); n_up = float(np.mean(S[i] <= W.nexcp_obs(past, day_target[i])))
            rows.append((col, int(i), c_nom[i], c_up[i], d_nom[i], d_up[i], n_nom, n_up))
    on = pd.DataFrame(rows, columns=["column", "day", "aci", "aci_up", "aci_day", "aci_day_up", "nexcp", "nexcp_up"])
    P = pd.concat([pd.read_csv(f, usecols=["column", "day", "cert_primary", "cov_primary", "level_primary", "split_0.2", "window_0.2"])
                   for f in sorted(glob.glob(os.path.join(RES, "confirm4", "daily_col*.csv.gz")))], ignore_index=True)
    P = P[P["cert_primary"].astype(str) == "True"].merge(on, on=["column", "day"], how="inner")
    P["q"] = (P["day"] - 180) // 90
    rules = {"certified": "cov_primary", "split": "split_0.2", "window28": "window_0.2", "aci": "aci", "aci_up": "aci_up",
             "aci_day": "aci_day", "aci_day_up": "aci_day_up", "nexcp": "nexcp", "nexcp_up": "nexcp_up"}

    def quarters(frame):
        g = frame.groupby(["column", "q"]).agg(n=("day", "size"), **{k: (v, "mean") for k, v in rules.items()})
        return g[g["n"] >= 45]

    g = quarters(P)
    out = dict(series=int(P.column.nunique()), certified_days=int(len(P)), quarters=int(len(g)),
               median_certified_level=float(P.level_primary.median()),
               median_over_series_of_mean_level=float(P.groupby("column").level_primary.mean().median()),
               median_over_series_of_median_level=float(P.groupby("column").level_primary.median().median()), rules={})
    for k, v in rules.items():
        out["rules"][k] = dict(coverage_pooled_over_days=float(P[v].mean()), coverage_median_over_series=float(P.groupby("column")[v].mean().median()),
                               quarters_below_080=float((g[k] < 0.8).mean()), quarters_below_075=float((g[k] < 0.75).mean()),
                               quarter_coverage_sd=float(g[k].std()))
    # the benchmark: the same days in random order
    rng = np.random.default_rng(0); reps = 200; acc = {k: [] for k in ("split", "aci", "aci_day", "nexcp")}
    groups = [grp for _, grp in P.groupby("column")]
    for _ in range(reps):
        sh = []
        for grp in groups:
            perm = rng.permutation(len(grp)); s2 = grp[["column", "day", "q"]].copy()
            for k in acc:
                s2[rules[k]] = grp[rules[k]].to_numpy()[perm]
            sh.append(s2)
        sh = pd.concat(sh); gg = sh.groupby(["column", "q"]).agg(n=("day", "size"), **{k: (rules[k], "mean") for k in acc}); gg = gg[gg["n"] >= 45]
        for k in acc:
            acc[k].append((float((gg[k] < 0.8).mean()), float((gg[k] < 0.75).mean()), float(gg[k].std())))
    out["days_in_random_order"] = {k: dict(quarters_below_080=float(np.mean([a[0] for a in v])), quarters_below_075=float(np.mean([a[1] for a in v])),
                                           quarter_coverage_sd=float(np.mean([a[2] for a in v])), repetitions=reps) for k, v in acc.items()}
    json.dump(out, open(os.path.join(OUT, "runS_online.json"), "w"), indent=1)
    lvl = out["median_over_series_of_median_level"]                       # the convention of the table's other rows

    def line(name, key, level):
        r = out["rules"][key]; b = 100 * r["quarters_below_080"]
        return f"{name} & -- & -- & -- & {level:.3f} & {r['coverage_median_over_series']:.3f} & {b:.3g} \\\\\n"

    with open(os.path.join(OUT, "tab_runs_online_nominal_body.tex"), "w") as fh:
        fh.write(line("NexCP", "nexcp", 0.8) + line("ACI, every hour", "aci", 0.8) + line("ACI, day ahead", "aci_day", 0.8))
    with open(os.path.join(OUT, "tab_runs_online_up_body.tex"), "w") as fh:
        fh.write(line("NexCP$^\\uparrow$", "nexcp_up", lvl) + line("ACI, day ahead$^\\uparrow$", "aci_day_up", lvl))
    print(json.dumps(out, indent=1))
