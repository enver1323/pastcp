"""Read the state-conditional certificate against Run S (computed after the runs).

For each rule, on the certified days of its qualifying series (at least 90 certified days):
  - days certified, and coverage given the past, after a good and after a bad day (the certificate's state);
  - series whose coverage after a bad day is below 0.8 (at least 20 such days); quarters below 0.8;
  - the same split by the previous day's coverage at the rule's own threshold (the audit state of Table 16);
  - for Run S, the drop after a bad day within 30-day blocks of one series, and coverage by days since the last
    day below 0.8 (how fast the target's displacement fades).
Q1: the constant target cost c0 each series' burn-in would state, and how many series stay certified with it.

Usage: python revision_state_audit.py SUPPLEMENT_RESULTS STATE_DIR OUT
"""
import glob
import os
import sys

import numpy as np
import pandas as pd

RES, STATE, OUT = sys.argv[1:4]
rng = np.random.default_rng(20261215)

S = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(STATE, "state_col*.csv.gz")))], ignore_index=True)
P = pd.concat([pd.read_csv(f, usecols=["column", "day", "cert_primary", "cov_primary", "level_primary"])
               for f in sorted(glob.glob(os.path.join(RES, "confirm4", "daily_col*.csv.gz")))], ignore_index=True)
P["cert_primary"] = P["cert_primary"].astype(str) == "True"
D = S.merge(P, on=["column", "day"], how="inner")
rules = {"Run S (label on the mean)": ("cert_primary", "cov_primary", "level_primary"),
         "given the state": ("cert_state", "cov_state", "level_state")}


def boot(df, col, mask):
    series = df["column"].unique()
    idx = {s: np.flatnonzero((df["column"] == s).to_numpy()) for s in series}
    x, m = df[col].to_numpy(), mask.to_numpy()
    draws = []
    for _ in range(2000):
        pick = np.concatenate([idx[s] for s in rng.choice(series, size=len(series))])
        sel = pick[m[pick]]
        draws.append(x[sel].mean() if len(sel) else np.nan)
    return np.nanpercentile(draws, [2.5, 97.5])


rows, lines = [], []
for name, (cc, cv, lv) in rules.items():
    n_cert = D.groupby("column")[cc].sum()
    qual = n_cert[n_cert >= 90].index
    q = D[D["column"].isin(qual)].sort_values(["column", "day"]).copy()
    prev = q.groupby("column")[cv].shift(1).where(q.groupby("column")["day"].shift(1) == q["day"] - 1)
    q["prev_low"] = prev < 0.8 - 1e-9
    c = q[q[cc]]
    r = dict(rule=name, qualifying=len(qual))
    r["share_good_days_certified"] = float(q.loc[~q["bad"], cc].mean())
    r["share_bad_days_certified"] = float(q.loc[q["bad"], cc].mean())
    for st, m in (("after good", ~c["bad"]), ("after bad", c["bad"])):
        r[f"cov {st}"] = float(c.loc[m, cv].mean()) if m.any() else np.nan
        lo, hi = boot(c, cv, m) if m.any() else (np.nan, np.nan)
        r[f"cov {st} low"], r[f"cov {st} high"] = lo, hi
    for st, m in (("after own low day", c["prev_low"]), ("after other days", ~c["prev_low"])):
        r[f"cov {st}"] = float(c.loc[m, cv].mean()) if m.any() else np.nan
    per = c[c["bad"]].groupby("column")[cv].agg(["mean", "size"])
    per = per[per["size"] >= 20]
    r["series_with_20_bad_days"], r["series_below_after_bad"] = len(per), int((per["mean"] < 0.8).sum())
    per2 = c[c["prev_low"]].groupby("column")[cv].agg(["mean", "size"])
    per2 = per2[per2["size"] >= 20]
    r["series_with_20_own_low"], r["series_below_after_own_low"] = len(per2), int((per2["mean"] < 0.8).sum())
    qs = []
    for s, h in q.groupby("column"):
        e = h["day"].to_numpy() - 180
        for _, hb in h.groupby(e // 90):
            ce = hb[hb[cc]]
            if len(hb) == 90 and len(ce) >= 45:
                qs.append(ce[cv].mean())
    r["quarters"], r["quarters_below"] = len(qs), float(np.mean(np.array(qs) < 0.8)) if qs else np.nan
    r["series_mean_ge_0.8"] = float((c.groupby("column")[cv].mean() >= 0.8).mean())
    # the drop after a day the rule itself covered below 0.8, pooled and within 30-day blocks of one series
    cc2 = c[prev.loc[c.index].notna()].copy()
    cc2["block"] = (cc2["day"] - 180) // 30
    r["share_after_own_low"] = float(cc2["prev_low"].mean())
    r["drop_own_low_pooled"] = float(cc2.loc[~cc2.prev_low, cv].mean() - cc2.loc[cc2.prev_low, cv].mean())
    gg = cc2.groupby(["column", "block", "prev_low"])[cv].agg(["mean", "size"]).unstack("prev_low").dropna()
    nb_, ng_ = gg[("size", True)], gg[("size", False)]
    kk = (nb_ >= 3) & (ng_ >= 3)
    r["drop_own_low_within_month"] = float(np.average((gg[("mean", False)] - gg[("mean", True)])[kk], weights=(nb_ * ng_ / (nb_ + ng_))[kk]))
    r["median_level_good"] = float(c.loc[~c["bad"], lv].median()) if (~c["bad"]).any() else np.nan
    r["median_level_bad"] = float(c.loc[c["bad"], lv].median()) if c["bad"].any() else np.nan
    rows.append(r)
T = pd.DataFrame(rows)
T.to_csv(os.path.join(OUT, "state_vs_runS.csv"), index=False)
print(T.T.to_string())

# Run S: time scale of the drop (the review's within-month reading), on its 168 qualifying series
n_cert = D.groupby("column")["cert_primary"].sum()
q = D[D["column"].isin(n_cert[n_cert >= 90].index)].sort_values(["column", "day"]).copy()
q = q[q["cert_primary"]]
prev = q.groupby("column")["cov_primary"].shift(1).where(q.groupby("column")["day"].shift(1) == q["day"] - 1)
A = q.assign(lowprev=prev < 0.8 - 1e-9).dropna(subset=["cov_primary"])
A = A[prev.notna()]
A["block"] = (A["day"] - 180) // 30
g = A.groupby(["column", "block", "lowprev"])["cov_primary"].agg(["mean", "size"]).unstack("lowprev").dropna()
nb, ng = g[("size", True)], g[("size", False)]
keep = (nb >= 3) & (ng >= 3)
w = (nb * ng / (nb + ng))[keep]
within = float(np.average((g[("mean", False)] - g[("mean", True)])[keep], weights=w))
pooled = float(A.loc[~A.lowprev, "cov_primary"].mean() - A.loc[A.lowprev, "cov_primary"].mean())
fade = []
for s, h in q.groupby("column"):
    low = h.loc[h["cov_primary"] < 0.8 - 1e-9, "day"].to_numpy()
    d = h["day"].to_numpy()
    j = np.searchsorted(low, d, side="left") - 1
    since = np.where(j >= 0, d - low[np.clip(j, 0, None)], 10 ** 6) if len(low) else np.full(len(d), 10 ** 6)
    fade.append(pd.DataFrame({"since": since, "cov": h["cov_primary"].to_numpy()}))
F = pd.concat(fade)
bins = [(1, 1, "1"), (2, 2, "2"), (3, 3, "3"), (4, 7, "4-7"), (8, 30, "8-30"), (31, 10 ** 7, ">30 or never")]
fade_rows = [dict(days_since=lab, share=float(((F.since >= lo) & (F.since <= hi)).mean()),
                  coverage=float(F.loc[(F.since >= lo) & (F.since <= hi), "cov"].mean())) for lo, hi, lab in bins]
pd.DataFrame(fade_rows).to_csv(os.path.join(OUT, "runS_fade.csv"), index=False)
print(f"\nRun S drop after a day below 0.8: pooled {pooled:.4f}, within 30-day blocks {within:.4f}")
print(pd.DataFrame(fade_rows).round(4).to_string(index=False))

# Q1: a constant c0 from each series' burn-in, paid every day on top of Run S's raise
c0 = S.groupby("column")["c0"].first()
R = P.merge(c0.rename("c0"), left_on="column", right_index=True)
R["cert_c0"] = R["cert_primary"] & ((R["level_primary"] - 0.8) + R["c0"] < 0.1)
stay = int((R.groupby("column")["cert_c0"].sum() >= 90).sum())
print(f"\nQ1: median c0 {c0.median():.2f} (10%-90%: {c0.quantile(.1):.2f}-{c0.quantile(.9):.2f}); "
      f"series still qualifying with a constant c0: {stay} of {int((P.groupby('column')['cert_primary'].sum() >= 90).sum())}")
with open(os.path.join(OUT, "q1_c0.txt"), "w") as f:
    f.write(f"median c0 {c0.median():.2f}; 10%-90% {c0.quantile(.1):.2f}-{c0.quantile(.9):.2f}; qualifying with constant c0: {stay}\n")
with open(os.path.join(OUT, "runS_timescale.txt"), "w") as f:
    f.write(f"pooled drop {pooled:.4f}\nwithin 30-day blocks {within:.4f}\n")

# LaTeX rows for the paper's table
fmt = lambda x, p=3: "--" if x != x else f"{x:.{p}f}"
pct = lambda x: "--" if x != x else f"{100 * x:.0f}\\%"
a, b = T.iloc[0], T.iloc[1]
body = [
    f"series that qualify & {int(a.qualifying)} & {int(b.qualifying)}\\\\",
    f"days certified, after a good day & {pct(a.share_good_days_certified)} & {pct(b.share_good_days_certified)}\\\\",
    f"days certified, after a bad day & {pct(a.share_bad_days_certified)} & {pct(b.share_bad_days_certified)}\\\\",
    f"coverage given the past, after a good day & {fmt(a['cov after good'])} & {fmt(b['cov after good'])}\\\\",
    f"coverage given the past, after a bad day & {fmt(a['cov after bad'])} & {fmt(b['cov after bad'])}\\\\",
    f"series below $0.8$ after a bad day & {int(a.series_below_after_bad)} of {int(a.series_with_20_bad_days)} & "
    f"{int(b.series_below_after_bad)} of {int(b.series_with_20_bad_days)}\\\\",
    f"days after a day it covered below $0.8$ & {pct(a.share_after_own_low)} & {pct(b.share_after_own_low)}\\\\",
    f"\\quad coverage drop after such a day, pooled & {fmt(a.drop_own_low_pooled)} & {fmt(b.drop_own_low_pooled)}\\\\",
    f"\\quad the same within 30 days of one series & {fmt(a.drop_own_low_within_month)} & {fmt(b.drop_own_low_within_month)}\\\\",
    f"quarters below $0.8$ & {100*a.quarters_below:.1f}\\% & {100*b.quarters_below:.1f}\\%\\\\",
    f"median level, after a good day & {fmt(a.median_level_good)} & {fmt(b.median_level_good)}\\\\",
]
with open(os.path.join(OUT, "tab_state_body.tex"), "w") as f:
    f.write("\n".join(body) + "\n")
