"""Audit of the three ways to treat the state's effect (revision_state_menu.py) on Run S's 311 client series. Post hoc.

Writes into OUT:
  tab_statemenu_body.tex  each rule on the series where all four new rules qualify (Run S on those of them where it does)
  tab_suff_body.tex     the sufficiency audit: coverage less promise within each state, by other features known beforehand
  menu_audit.txt        the numbers quoted in the paper (offset exceeded, cycle against what was paid, attributions)
Every comparison is on per-series means over a state's certified days (a day has only 24 scores); a series is below its
promise if its mean is, and significantly below if by more than two standard errors.
Usage: python revision_state_menu_audit.py MENU_DIR RUNS_DIR OUT
"""
import glob
import os
import sys

import numpy as np
import pandas as pd

MENU, RUNS, OUT = sys.argv[1:4]
MIN_DAYS, MIN_STATE = 90, 20
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(0)

D = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(MENU, "menu_col*.csv.gz")))], ignore_index=True)
for k in ("bad", "pooled_cert", "offset_lo_cert", "offset_hi_cert", "state_cert"):
    D[k] = D[k].astype(str) == "True"
P = pd.concat([pd.read_csv(f, usecols=["column", "day", "cert_primary", "cov_primary"])
               for f in sorted(glob.glob(os.path.join(RUNS, "daily_col*.csv.gz")))], ignore_index=True)
P["cert_primary"] = P["cert_primary"].astype(str) == "True"
D = D.merge(P, on=["column", "day"], how="left")
D["cert_primary"] = D["cert_primary"].fillna(False).astype(bool)
for a in ("pooled", "offset_hi", "runS"):
    D[f"{a}_promise"] = 0.8
ARMS = {"pooled": ("pooled_cert", "pooled_cov", "pooled_promise"),
        "offset_lo": ("offset_lo_cert", "offset_lo_cov", "offset_lo_promise"),
        "offset_hi": ("offset_hi_cert", "offset_hi_cov", "offset_hi_promise"),
        "state": ("state_cert", "state_cov", "state_promise"),
        "runS": ("cert_primary", "cov_primary", "runS_promise")}
qual = {a: set(D.groupby("column")[c].sum().pipe(lambda n: n[n >= MIN_DAYS].index)) for a, (c, _, _) in ARMS.items()}
common = set.intersection(*[qual[a] for a in ("pooled", "offset_lo", "offset_hi", "state")])
lines = [f"qualifying: " + ", ".join(f"{a} {len(q)}" for a, q in qual.items()), f"common to the four new rules: {len(common)}"]


def per_series(c, cv, pr):
    g = c.assign(m=c[cv] - c[pr]).groupby("column")["m"]
    t = pd.DataFrame({"mean": g.mean(), "sd": g.std(), "n": g.size()})
    t = t[t["n"] >= MIN_STATE]
    t["se"] = t["sd"] / np.sqrt(t["n"])
    return t


res = {}
for a, (cc, cv, pr) in ARMS.items():
    series = common & qual[a]
    q = D[D["column"].isin(series)]
    r = {"series": len(series), "days": int(q[cc].sum())}
    for st, lab in ((False, "good"), (True, "bad")):
        g = q[q["bad"] == st]
        c = g[g[cc]]
        t = per_series(c, cv, pr)
        r.update({f"{lab}_share": g[cc].mean(), f"{lab}_promise": c[pr].median() if len(c) else np.nan,
                  f"{lab}_cov": c[cv].mean() if len(c) else np.nan, f"{lab}_med": t["mean"].median() if len(t) else np.nan,
                  f"{lab}_p5": t["mean"].quantile(0.05) if len(t) else np.nan, f"{lab}_below": int((t["mean"] < 0).sum()),
                  f"{lab}_sig": int((t["mean"] < -2 * t["se"]).sum()), f"{lab}_n": len(t)})
    res[a] = r
    lines.append(f"{a}: {r}")

cols = ["pooled", "offset_lo", "offset_hi", "state", "runS"]


def f3(x, sign=False):
    return "--" if not np.isfinite(x) else (f"${x:+.3f}$" if sign else f"{x:.3f}")


rows = [("states about the state's effect", ["nothing", "offset", "offset", "nothing", "label gap"]),
        ("\\quad claims coverage of the law", ["pooled", "given state", "given state", "given state", "given label"]),
        ("series", [str(res[c]["series"]) for c in cols]),
        ("series-days certified", [f"{res[c]['days']:,}".replace(",", "{,}") for c in cols])]
for lab, head in (("good", "after a good day"), ("bad", "after a bad day")):
    rows += [(f"\\emph{{{head}}}: days certified", [f"{100 * res[c][f'{lab}_share']:.0f}\\%" for c in cols]),
             ("\\quad promise (median)", [f"{res[c][f'{lab}_promise']:.2f}" if np.isfinite(res[c][f'{lab}_promise']) else "--" for c in cols]),
             ("\\quad coverage", [f3(res[c][f"{lab}_cov"]) for c in cols]),
             ("\\quad series' margin: median", [f3(res[c][f"{lab}_med"], True) for c in cols]),
             ("\\quad \\phantom{series' margin:} 5th pct.", [f3(res[c][f"{lab}_p5"], True) for c in cols]),
             ("\\quad series below / significantly", [f"{res[c][f'{lab}_below']} / {res[c][f'{lab}_sig']} of {res[c][f'{lab}_n']}" for c in cols])]
with open(os.path.join(OUT, "tab_statemenu_body.tex"), "w") as fh:
    for lab, vals in rows:
        fh.write(lab + " & " + " & ".join(vals) + "\\\\\n")

# the stated offset against what happened later (the price of stating instead of certifying)
s = D.groupby("column").first()
c = D[D["pooled_cert"] & D["column"].isin(qual["pooled"])].copy()
real = c.groupby("column").apply(lambda g: g["pooled_cov"].mean() - g.loc[g["bad"], "pooled_cov"].mean() if g["bad"].sum() >= MIN_STATE else np.nan)
cmp_ = pd.DataFrame({"stated": s["c0_bad"], "realised": real}).dropna()
c["quarter"] = (c["day"] - 180) // 90
qq = c.groupby(["column", "quarter"]).apply(lambda g: g["pooled_cov"].mean() - g.loc[g["bad"], "pooled_cov"].mean() if g["bad"].sum() >= 10 else np.nan).dropna()
qq = qq.to_frame("realised").join(s["c0_bad"].rename("stated"), on="column")
lines.append(f"offset after a bad day: stated median {s['c0_bad'].median():.2f} (IQR {s['c0_bad'].quantile(.25):.2f}-{s['c0_bad'].quantile(.75):.2f}); "
             f"realised over the whole evaluation median {cmp_['realised'].median():.3f}; exceeded on {100 * (cmp_['realised'] > cmp_['stated']).mean():.0f}% of {len(cmp_)} series "
             f"and in {100 * (qq['realised'] > qq['stated']).mean():.0f}% of {len(qq)} series-quarters; by more than 0.03 in {100 * (qq['realised'] > qq['stated'] + 0.03).mean():.0f}%")

# attribution (the reviewer's control): what each step changes
lines.append(f"Run S's label gap: qualifying with the label (Run S) {len(qual['runS'])}, without (pooled) {len(qual['pooled'])}")
both = D[D["bad"] & D["pooled_cert"] & D["state_cert"]]
lines.append(f"bad days certified by both pooled and state rules: {len(both)}; coverage pooled {both['pooled_cov'].mean():.3f}, state {both['state_cov'].mean():.3f}")

# the cycle against what the level paid
for a, cyc in (("state", "cycle_state"),):
    cc = D[D[f"{a}_cert"]]
    for st, lab in ((False, "good"), (True, "bad")):
        g = cc[cc["bad"] == st]
        lines.append(f"cycle term, {a} rule after a {lab} day: median |.| {g[cyc].abs().median():.4f}, 99th pct {g[cyc].abs().quantile(.99):.4f}; "
                     f"paid e_cyc median {g['state_ec'].median():.4f}; |cycle| above e_cyc on {100 * (g[cyc].abs() > g['state_ec']).mean():.1f}% of days, "
                     f"above e + e_cyc on {100 * (g[cyc].abs() > g['state_ec'] + g['state_e']).mean():.1f}%")
lines.append(f"stated cycle amplitude g: median {s['g'].median():.3f}, IQR {s['g'].quantile(.25):.3f}-{s['g'].quantile(.75):.3f}")
lines.append(f"pooled rule's paid cycle allowance: median {D.loc[D['pooled_cert'], 'pooled_ec'].median():.4f}")

# sufficiency: coverage less promise within each state, by features known beforehand (state rule, and the pooled threshold)
D = D.sort_values(["column", "day"])


def since_bad(g):
    out, last = [], None
    for d, b in zip(g["day"], g["bad"]):
        last = d if b else last
        out.append(np.nan if last is None else d - last)
    return pd.Series(out, index=g.index)


D["since"] = D.groupby("column", group_keys=False).apply(since_bad)
D["prevbad"] = D.groupby("column")["bad"].shift(1)


def boot_mean(g, col):
    per = g.groupby("column")[col].agg(["sum", "size"])
    vals = []
    for _ in range(400):
        b = per.sample(len(per), replace=True, random_state=int(rng.integers(1 << 31)))
        vals.append(b["sum"].sum() / b["size"].sum())
    return np.percentile(vals, [2.5, 97.5])


srows = []
for a, (cc, cv, pr) in (("state", ARMS["state"]), ("pooled", ARMS["pooled"])):
    c = D[D[cc] & D["column"].isin(qual[a])].copy()
    c["m"] = c[cv] - c[pr]
    good, bad = c[~c["bad"]].copy(), c[c["bad"]].copy()
    good["f"] = pd.cut(good["since"], [0, 1, 3, 7, 30, 1e9], labels=["first good day after a bad one", "2--3 days after", "4--7 days after", "8--30 days after", "over 30 days after"])
    bad["f"] = np.where(bad["prevbad"] == True, "second or later bad day in a row", "first bad day")  # noqa: E712
    for lab, g in (("good", good), ("bad", bad)):
        for k, h in g.groupby("f", observed=True, sort=True):
            lo, hi = boot_mean(h, "m")
            srows.append((a, lab, k, len(h), h["m"].mean(), lo, hi))
        g["p"] = g["day"] % 7
        pm = g.groupby("p")["m"].mean()
        srows.append((a, lab, "place in the week: range of means", len(g), pm.max() - pm.min(), np.nan, np.nan))
S_ = pd.DataFrame(srows, columns=["rule", "state", "feature", "days", "margin", "lo", "hi"])
S_.to_csv(os.path.join(OUT, "sufficiency.csv"), index=False)
with open(os.path.join(OUT, "tab_suff_body.tex"), "w") as fh:
    for st, lab in (("good", "after a good day"), ("bad", "after a bad day")):
        fh.write(f"\\multicolumn{{4}}{{@{{}}l}}{{\\emph{{{lab}}}}}\\\\\n")
        a_ = S_[(S_.rule == "state") & (S_.state == st)].set_index("feature")
        b_ = S_[(S_.rule == "pooled") & (S_.state == st)].set_index("feature")
        for k in a_.index:
            ra, rb = a_.loc[k], b_.loc[k]
            if k.startswith("place"):
                fh.write(f"\\quad {k} & & {ra.margin:.3f} & {rb.margin:.3f}\\\\\n")
            else:
                fh.write(f"\\quad {k} & {int(ra.days):,} & ${ra.margin:+.3f}$ ({ra.lo:.3f}--{ra.hi:.3f}) & ${rb.margin:+.3f}$\\\\\n".replace(",", "{,}", 1))
lines.append("sufficiency table:\n" + S_.round(3).to_string(index=False))
open(os.path.join(OUT, "menu_audit.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
