"""Reviewer's checks for round 10 (not part of the supplement), on the account's days (the pooled rule's certified days):
(1) the weekday's shortfall after good days under day-ahead ACI at four steps, recomputed without the authors' account;
(2) is that shortfall a property of feedback or of the day-ahead form? ACI updated every hour (step 0.005);
(3) the untested sentence "a rule calibrated within weekdays would move the question to the next refinement": a window of the
    eight most recent days with the target's weekday, and one within weekday and state.
Shortfall: mean coverage over good days less the mean in the worst weekday, pooled over series-days.
Usage: python review10_checks.py SUPP_ADDITIONS SUPPLEMENT_CODE DATA MENU_DIR OUT_JSON"""
import glob, json, os, sys
import numpy as np, pandas as pd

SA, CODE, DATA, MENU, OUT = sys.argv[1:6]
sys.path.insert(0, SA); sys.path.insert(0, os.path.abspath(CODE))
import revision_state_menu as M
import revision_runS_online as RO
M.load_helpers(CODE)
GAMMAS = (0.005, 0.01, 0.02, 0.05); A0 = 0.2
A = pd.read_csv(DATA, header=None).to_numpy(float); total = A.sum(1); rows = []
for f in sorted(glob.glob(os.path.join(MENU, "menu_col*.csv.gz"))):
    d = pd.read_csv(f); col = int(d.column.iloc[0]); S = M.C4.scores(A, total, col); n = len(S)
    cert = dict(zip(d.day, d.pooled_cert.astype(str) == "True")); badm = dict(zip(d.day, d.bad.astype(str) == "True")); bad = M.bad_states(S)
    lev = {g: A0 for g in GAMMAS}; cov = {g: np.full(n, np.nan) for g in GAMMAS}
    wk = np.full(n, np.nan); wks = np.full(n, np.nan); hw = {p: [] for p in range(7)}; hws = {(p, s): [] for p in range(7) for s in (False, True)}
    for i in range(28, n):
        w = np.sort(np.concatenate(S[i - 28:i]))
        for g in GAMMAS:
            a = lev[g]; q = np.inf if a <= 0 else (0.0 if a >= 1 else float(np.quantile(w, 1 - a)))
            miss = S[i] > q; cov[g][i] = 1.0 - miss.mean(); lev[g] = a + g * float((A0 - miss).sum())
        if i >= 29:
            p = i % 7; s = bool(bad[i])
            if len(hw[p]) >= 4:
                wk[i] = float(np.mean(S[i] <= np.quantile(np.concatenate([S[j] for j in hw[p][-8:]]), 1 - A0)))
            h = hws[(p, s)]
            base = np.concatenate([S[j] for j in h[-8:]]) if len(h) >= 4 else (np.concatenate([S[j] for j in hw[p][-8:]]) if len(hw[p]) >= 4 else None)
            if base is not None:
                wks[i] = float(np.mean(S[i] <= np.quantile(base, 1 - A0)))
            hw[p].append(i); h.append(i)
    x = np.concatenate(S); hour = RO.aci_cover(x, np.full(len(x), A0)).reshape(n, -1).mean(1)
    for i in d.day.to_numpy():
        if cert[i]:
            assert badm[i] == bool(bad[i])
            r = dict(column=col, day=int(i), bad=bool(bad[i]), wd=int(i % 7), aci_hourly=hour[i], within_weekday=wk[i], within_weekday_state=wks[i])
            r.update({f"aci_{g}": cov[g][i] for g in GAMMAS}); rows.append(r)
P = pd.DataFrame(rows); out = dict(series=int(P.column.nunique()), days=int(len(P)), share_bad=float(P.bad.mean()), rules={})
for k in [f"aci_{g}" for g in GAMMAS] + ["aci_hourly", "within_weekday", "within_weekday_state"]:
    X = P.dropna(subset=[k]); G = X[~X.bad]; cells = G.groupby("wd")[k].mean()
    out["rules"][k] = dict(all=float(X[k].mean()), after_bad=float(X[X.bad][k].mean()), after_good=float(G[k].mean()),
                           weekday_shortfall_good=float(G[k].mean() - cells.min()), worst_weekday_good=float(cells.min()), worst_place=int(cells.idxmin()),
                           best_weekday_good=float(cells.max()), days_used=int(len(X)))
json.dump(out, open(OUT, "w"), indent=1); print(json.dumps(out, indent=1))
