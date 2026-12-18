"""Audit of the certificate given a state with a level per state (revision_state_levels.py) against Run S, against Run S
withheld after a bad day, and of the known-truth simulation (revision_state_sim.py). Computed after the runs.

Writes, into OUT: tab_levels_body.tex, tab_sim_body.tex, levels_audit.txt, levels_by_series.csv.
Usage: python revision_state_levels_audit.py SUPPLEMENT_CODE LEVELS_DIR SIM_CSV OUT
"""
import glob
import os
import sys

import numpy as np
import pandas as pd

CODE, LV, SIM, OUT = sys.argv[1:5]
BURN, MIN_DAYS, MIN_STATE_DAYS = 180, 90, 20
os.makedirs(OUT, exist_ok=True)

S = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(LV, "levels_col*.csv.gz")))], ignore_index=True)
P = pd.concat([pd.read_csv(f, usecols=["column", "day", "cert_primary", "cov_primary", "level_primary", "phi", "gap"])
               for f in sorted(glob.glob(os.path.join(CODE, "results", "confirm4", "daily_col*.csv.gz")))], ignore_index=True)
P["cert_primary"] = P["cert_primary"].astype(str) == "True"
D = S.merge(P, on=["column", "day"], suffixes=("", "_runS"))
D["cert"] = D["cert"].astype(str) == "True"
D["bad"] = D["bad"].astype(str) == "True"
D["withheld"] = D["cert_primary"] & ~D["bad"]

RULES = {  # name: (certified column, coverage column, promised level of a certified day)
    "Run S": ("cert_primary", "cov_primary", lambda d: pd.Series(0.8, index=d.index)),
    "Run S withheld": ("withheld", "cov_primary", lambda d: pd.Series(0.8, index=d.index)),
    "levels per state": ("cert", "cov", lambda d: 1 - d["alpha_s"]),
}
res, lines = {}, []
for name, (cc, cv, promise) in RULES.items():
    n = D.groupby("column")[cc].sum()
    qual = n[n >= MIN_DAYS].index
    q = D[D["column"].isin(qual)]
    r = dict(qualify=len(qual), certified=int(D[cc].sum()))
    for st, lab in ((False, "good"), (True, "bad")):
        qs = q[q["bad"] == st]
        cs = qs[qs[cc]]
        r[f"share_{lab}"] = float(qs[cc].mean()) if len(qs) else np.nan
        r[f"days_{lab}"] = len(cs)
        if len(cs):
            pr = promise(cs)
            per = cs.assign(short=cs[cv] - pr).groupby("column")["short"].agg(["mean", "size"])
            per = per[per["size"] >= MIN_STATE_DAYS]
            r[f"promise_{lab}"] = float(pr.median())
            r[f"cov_{lab}"] = float(cs[cv].mean())
            r[f"margin_{lab}"] = float((cs[cv] - pr).mean())
            r[f"below_{lab}"] = (int((per["mean"] < 0).sum()), len(per))
            r[f"daysbelow_{lab}"] = float((cs[cv] < pr).mean())
        else:
            r.update({f"promise_{lab}": np.nan, f"cov_{lab}": np.nan, f"margin_{lab}": np.nan, f"below_{lab}": (0, 0), f"daysbelow_{lab}": np.nan})
    res[name] = r
    lines.append(f"{name}: {r}")


def f3(x):
    return "--" if not np.isfinite(x) else f"{x:.3f}"


def pct(x):
    return "--" if not np.isfinite(x) else f"{100 * x:.0f}\\%"


def promise_txt(r, lab, name):
    if not np.isfinite(r[f"promise_{lab}"]):
        return "none"
    return f"{r[f'promise_{lab}']:.2f}" + (" (median)" if name == "levels per state" and lab == "bad" else "")


cols = list(RULES)
rows = [("series that qualify", [str(res[c]["qualify"]) for c in cols]),
        ("series-days certified", [f"{res[c]['certified']:,}".replace(",", "{,}") for c in cols])]
for lab, head in (("good", "after a good day"), ("bad", "after a bad day")):
    rows += [(f"\\emph{{{head}}}: days certified", [pct(res[c][f"share_{lab}"]) for c in cols]),
             ("\\quad level promised", [promise_txt(res[c], lab, c) for c in cols]),
             ("\\quad coverage given the past", [f3(res[c][f"cov_{lab}"]) for c in cols]),
             ("\\quad coverage less the promise", [f3(res[c][f"margin_{lab}"]) for c in cols]),
             ("\\quad days covered below the promise", [pct(res[c][f"daysbelow_{lab}"]) for c in cols]),
             ("\\quad series below their promise", [("%d of %d" % res[c][f"below_{lab}"]) if res[c][f"below_{lab}"][1] else "--" for c in cols])]
with open(os.path.join(OUT, "tab_levels_body.tex"), "w") as fh:
    for lab, vals in rows:
        fh.write(lab + " & " + " & ".join(vals) + "\\\\\n")

# why more series qualify: Run S pays a stated label gap; an observed state pays none
ser = D.groupby("column").agg(runS=("cert_primary", "sum"), lev=("cert", "sum"), gap=("gap", "first"), phi=("phi", "first"),
                              alpha_bad=("alpha_s", lambda a: np.nan))
ser["alpha_bad"] = D[D["bad"]].groupby("column")["alpha_s"].first()
ser["alpha_good"] = D[~D["bad"]].groupby("column")["alpha_s"].first()
ser["q_runS"], ser["q_lev"] = ser["runS"] >= MIN_DAYS, ser["lev"] >= MIN_DAYS
ser.to_csv(os.path.join(OUT, "levels_by_series.csv"))
both, only_lev, only_runS = ser[ser.q_runS & ser.q_lev], ser[~ser.q_runS & ser.q_lev], ser[ser.q_runS & ~ser.q_lev]
lines.append(f"qualify under both {len(both)}, only levels per state {len(only_lev)}, only Run S {len(only_runS)}")
lines.append(f"Run S stated label gap, median: qualifying under Run S {ser[ser.q_runS].gap.median():.3f}; not qualifying under Run S {ser[~ser.q_runS].gap.median():.3f}; "
             f"infinite gap (no certificate possible) in {int(np.isinf(ser.gap).sum())} series")
lines.append(f"stated phi, median: qualifying under Run S {ser[ser.q_runS].phi.median():.2f}; not {ser[~ser.q_runS].phi.median():.2f}")
lines.append("stated alpha after a bad day, series: " + str(ser["alpha_bad"].value_counts(dropna=False).sort_index().to_dict()))
lines.append("stated alpha after a good day, series: " + str(ser["alpha_good"].value_counts(dropna=False).sort_index().to_dict()))

# the burn-in carries no weight: share of good-state days certified by time since the burn-in
D["since"] = D["day"] - BURN
for lo, hi in ((0, 180), (180, 365), (365, 10_000)):
    m = (~D["bad"]) & (D["since"] >= lo) & (D["since"] < hi)
    lines.append(f"good-state days {lo}-{hi} days after the burn-in: levels per state certifies {D.loc[m, 'cert'].mean()*100:.0f}%, Run S {D.loc[m, 'cert_primary'].mean()*100:.0f}%")

# the weekly cycle under state weights (Lemma 5 balances the week only for age weights)
c = D[D["cert"]]
lines.append("cycle term |.| under state weights: median %.4f, 99th pct %.4f, max %.4f; under age weights: median %.4f, 99th pct %.4f; "
             "largest ratio to the water level %.3f (99th pct %.3f)" % (
                 c.cycle_state.abs().median(), c.cycle_state.abs().quantile(.99), c.cycle_state.abs().max(),
                 c.cycle_age.abs().median(), c.cycle_age.abs().quantile(.99),
                 (c.cycle_state.abs() / c.mu_s).max(), (c.cycle_state.abs() / c.mu_s).quantile(.99)))
lines.append("share of bad days by weekday (place in the week, pooled): " +
             str(D.assign(p=D["day"] % 7).groupby("p")["bad"].mean().round(3).to_dict()))

# the simulation
sim = pd.read_csv(SIM)
sim["cert"] = sim["cert"].astype(str) == "True"
sim["fail"] = sim["fail"].astype(str) == "True"
srows = []
for (world, st), g in sim.groupby(["world", "state"], sort=False):
    cg = g[g["cert"]]
    lvl = 1 - g["alpha"].iloc[0]
    srows.append((world, "bad" if st else "good", lvl, g["cert"].mean(), g["fail"].mean(), cg["cov"].mean(),
                  (cg["cov"] - lvl).quantile(0.05), g["pooled_fail"].astype(str).eq("True").mean(), g["pooled_cov"].mean()))
    lines.append(f"sim {srows[-1]}")
with open(os.path.join(OUT, "tab_sim_body.tex"), "w") as fh:
    for w, st, lvl, cert, fail, cov, m5, pf, pc in srows:
        fh.write(f"{w} & {st} & {lvl:.2f} & {100*cert:.0f}\\% & {100*fail:.1f}\\% & {cov:.3f} & ${m5:+.3f}$ & {100*pf:.1f}\\% & {pc:.3f}\\\\\n")

open(os.path.join(OUT, "levels_audit.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
