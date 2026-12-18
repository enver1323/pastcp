"""Reviewer's checks for round 9 (not part of the supplement). On the account's days (the pooled rule's certified days):
(1) is "feedback leaves the days after a bad day below target" a property of feedback or of the step size 0.005?
    Day-ahead ACI aimed at 0.8 with steps 0.005 (the paper's), 0.01, 0.02 and 0.05: coverage on all days, after bad and after
    good days, quarters, and the threshold relative to split conformal's at level 0.8;
(2) a rule a practitioner would try first: a 28-day window calibrated within the target's state (no certificate).
Usage: python review9_checks.py SUPP_ADDITIONS SUPPLEMENT_CODE DATA MENU_DIR OUT_JSON"""
import glob, json, os, sys
import numpy as np, pandas as pd

SA, CODE, DATA, MENU, OUT = sys.argv[1:6]
sys.path.insert(0, SA); sys.path.insert(0, os.path.abspath(CODE))
import revision_state_menu as M
M.load_helpers(CODE)
GAMMAS = (0.005, 0.01, 0.02, 0.05); A0 = 0.2
A = pd.read_csv(DATA, header=None).to_numpy(float); total = A.sum(1); rows = []
for f in sorted(glob.glob(os.path.join(MENU, "menu_col*.csv.gz"))):
    d = pd.read_csv(f); col = int(d.column.iloc[0]); S = M.C4.scores(A, total, col); n = len(S)
    cert = dict(zip(d.day, d.pooled_cert.astype(str) == "True")); bad = dict(zip(d.day, d.bad.astype(str) == "True"))
    lev = {g: A0 for g in GAMMAS}; cov = {g: np.full(n, np.nan) for g in GAMMAS}; thr = {g: np.full(n, np.nan) for g in GAMMAS}
    mond = np.full(n, np.nan); hist = {True: [], False: []}
    for i in range(28, n):
        w = np.sort(np.concatenate(S[i - 28:i]))
        for g in GAMMAS:
            a = lev[g]; q = np.inf if a <= 0 else (0.0 if a >= 1 else float(np.quantile(w, 1 - a)))
            miss = S[i] > q; cov[g][i] = 1.0 - miss.mean(); thr[g][i] = q; lev[g] = a + g * float((A0 - miss).sum())
        if i in bad:
            s = bad[i]
            if len(hist[s]) >= 28:
                q = float(np.quantile(np.concatenate([S[j] for j in hist[s][-28:]]), 1 - A0)); mond[i] = float((S[i] <= q).mean())
            hist[s].append(i)
    for i in d.day.to_numpy():
        if not cert[i]:
            continue
        base = float(np.quantile(np.concatenate(S[:i]), 1 - A0))
        r = dict(column=col, day=int(i), bad=bool(bad[i]), mondrian=mond[i])
        for g in GAMMAS:
            r[f"aci_{g}"] = cov[g][i]; r[f"w_{g}"] = thr[g][i] / base
        rows.append(r)
P = pd.DataFrame(rows); P["q"] = (P.day - 180) // 90
keep = P[P.bad].groupby("column").size(); keep = keep[keep >= 20].index; Q = P[P.column.isin(keep)]
rng = np.random.default_rng(0); out = dict(series=int(P.column.nunique()), series_with_20_bad_days=int(len(keep)), days=int(len(P)), share_bad=float(P.bad.mean()), rules={})
for k in [f"aci_{g}" for g in GAMMAS] + ["mondrian"]:
    X = Q.dropna(subset=[k])
    allm, badm, goodm = X.groupby("column")[k].mean(), X[X.bad].groupby("column")[k].mean(), X[~X.bad].groupby("column")[k].mean()
    idx = [rng.integers(0, len(badm), len(badm)) for _ in range(1000)]
    ci = lambda v: [float(np.quantile([v.to_numpy()[i].mean() for i in idx], p)) for p in (0.025, 0.975)]
    gq = X.groupby(["column", "q"]).agg(n=("day", "size"), c=(k, "mean")); gq = gq[gq.n >= 45]
    r = dict(all=float(allm.mean()), after_bad=float(badm.mean()), after_bad_ci=ci(badm), after_good=float(goodm.mean()), effect=float((allm - badm).mean()),
             quarters=int(len(gq)), quarters_below_080=float((gq.c < 0.8).mean()), worst_quarter=float(gq.c.min()), quarter_sd=float(gq.c.std()))
    if k.startswith("aci_"):
        w = X["w_" + k[4:]]
        r.update(threshold_mean=float(w[np.isfinite(w)].mean()), threshold_median=float(w.median()), share_infinite=float(np.isinf(w).mean()),
                 threshold_sd_within_series=float(X.assign(w=w.where(np.isfinite(w))).groupby("column").w.std().mean()))
    out["rules"][k] = r
json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps(out, indent=1))
