"""Rounds 8 and 9, computed after the runs: what uncertified rules that react to the data control, and what they leave, on the
paper's own yardsticks. The rules: ACI with one threshold a day (the rule of revision_runS_online.aci_day_cover), at several
targets and at several step sizes, and a 28-day window calibrated within the target's state.

(A) Run S, the price of a floor on a quarterly average. ACI aimed at 0.80 to 0.85 (step 0.005) and aimed at 0.80 with steps
    0.01, 0.02 and 0.05, on the 168 qualifying series: share of quarters below 0.8, the lowest quarter, the spread across
    quarters, the threshold relative to split conformal's at level 0.8 (the unit of the stored widths), the share of days whose
    threshold is unbounded, and the lag-one autocorrelation of daily coverage, beside the certificate's.
(B) A state the rules see, and one they do not, on three data sets. For every series in a rule file's results
    (revision_state_menu.py), a rule's daily coverage replaces the pooled certificate's (column pooled_cov) in a temporary copy
    of the results, and revision_state_account.py, unchanged, is run on the copy with the arguments of the paper's account. Its
    "effect" of a bad day, its margins after bad and good days (coverage less 0.8) and its shortfall relative to the weekday are
    then the rule's, on the same series and days and with the same intervals as the paper's for the pooled certificate. Rules:
    ACI aimed at 0.8 with steps 0.005, 0.01, 0.02 and 0.05, and the 28 most recent days in the target's state (the plain 28-day
    window while fewer than seven such days exist). Only the account's outputs are kept.
(C) The synthetic study: each rule's coverage given the past in each world (median, 5th percentile, lowest).

Writes feedback.json, tab_aci_targets_body.tex, tab_feedback_rules_body.tex, and tab_effect_rules_body.tex and
tab_effect_weekday_body.tex (rows of the paper's table of the state's effect).
Usage: python revision_feedback.py SUPPLEMENT_CODE SUPPLEMENT_RESULTS RESULTS_REVISION ELECTRICITY TRAFFIC ISONE OUT [--tables-only]
       (--tables-only rewrites the table bodies from OUT/feedback.json)
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CODE, RES, RR, ELEC, TRAF, ISONE, OUT = sys.argv[1:8]
sys.path.insert(0, HERE); sys.path.insert(0, os.path.abspath(CODE))
import revision_state_menu as M  # noqa: E402
import revision_runS_online as RO  # noqa: E402
M.load_helpers(CODE)
os.makedirs(OUT, exist_ok=True)
LEVELS = (0.80, 0.81, 0.82, 0.83, 0.85)          # targets, at the step of the runs
STEPS = (0.005, 0.01, 0.02, 0.05)                # steps, at the target 0.8; the first is the step of the runs
assert STEPS[0] == RO.GAMMA
NAMES = ("electricity", "traffic", "isone")


def aci_day(S, a, gamma=RO.GAMMA):
    """revision_runS_online.aci_day_cover with a step size, returning also each day's threshold."""
    cov = np.full(len(S), np.nan); thr = np.full(len(S), np.nan); lev = a
    for i in range(28, len(S)):
        w = np.concatenate(S[i - 28:i])
        q = np.inf if lev <= 0 else (0.0 if lev >= 1 else float(np.quantile(w, 1 - lev)))
        miss = S[i] > q; cov[i] = 1.0 - float(miss.mean()); thr[i] = q; lev += gamma * float((a - miss).sum())
    return cov, thr


def within_state(S, bad, a):
    """The 28 most recent days in the target's state, at level 1 - a; the plain 28-day window while fewer than seven exist."""
    cov = np.full(len(S), np.nan); hist = {True: [], False: []}
    for i in range(29, len(S)):
        h = hist[bool(bad[i])]
        w = np.concatenate([S[j] for j in h[-28:]]) if len(h) >= 7 else np.concatenate(S[i - 28:i])
        cov[i] = float(np.mean(S[i] <= np.quantile(w, 1 - a))); h.append(i)
    return cov


def rule_key(g):
    return f"aci_step{g:g}"


def tables(m):
    """The table bodies of the paper, from the stored numbers."""
    A, B = m["run_s"], m["state_effect"]
    with open(os.path.join(OUT, "tab_aci_targets_body.tex"), "w") as fh:
        def line(name, level, step, r):
            return (f"{name} & {level:.3f} & {step} & {100 * r['quarters_below_080']:.1f}\\% & {r['worst_quarter']:.2f} & {r['quarter_sd']:.3f} & "
                    f"{r['threshold_vs_split_nominal_mean']:.2f} & {100 * r['share_unbounded']:.1f}\\%\\\\\n")
        fh.write(line("Certificate", A["certificate_level_median"], "--", A["rules"]["cert"]) + "\\midrule\n")
        for lv in LEVELS:
            fh.write(line("ACI", lv, f"{STEPS[0]:g}", A["rules"][f"aci{round(100 * lv)}"]))
        fh.write("\\midrule\n")
        for g in STEPS[1:]:
            fh.write(line("ACI", 0.8, f"{g:g}", A["rules"][rule_key(g)]))
    rows = [("pooled_certificate", "Pooled certificate")] + [(rule_key(g), f"ACI, step ${g:g}$") for g in STEPS] + [("within_state", "28 days within the state")]
    with open(os.path.join(OUT, "tab_feedback_rules_body.tex"), "w") as fh:
        for key, label in rows:
            top, low = [label], [""]
            for k in NAMES:
                x = B[k][key]
                top += [f"${0.8 + x['after_bad']:.3f}$", f"${0.8 + x['after_good']:.3f}$", f"${x['weekday_good']['shortfall']:.3f}$"]
                low += ["{\\scriptsize$(%.3f,%.3f)$}" % tuple(0.8 + v for v in x["after_bad_ci"]), "",
                        "{\\scriptsize$(%.3f,%.3f)$}" % tuple(x["weekday_good"]["ci"])]
            fh.write(" & ".join(top) + "\\\\\n" + " & ".join(low) + "\\\\\\addlinespace[1pt]\n")
            if key == "pooled_certificate":
                fh.write("\\midrule\n")
    with open(os.path.join(OUT, "tab_effect_rules_body.tex"), "w") as fh:
        def pair(x):
            return f"${0.8 + x['after_bad']:.3f}$\\,/\\,${0.8 + x['after_good']:.3f}$"
        fh.write("after a bad\\,/\\,a good day: pooled & " + " & ".join(pair(B[k]["pooled_certificate"]) for k in NAMES) + "\\\\\n")
        for g in STEPS[:3]:
            fh.write(f"\\quad ACI, step ${g:g}$ & " + " & ".join(pair(B[k][rule_key(g)]) for k in NAMES) + "\\\\\n")
        fh.write("\\quad 28 days within the state & " + " & ".join(pair(B[k]["within_state"]) for k in NAMES) + "\\\\\\addlinespace[1pt]\n")
    with open(os.path.join(OUT, "tab_effect_weekday_body.tex"), "w") as fh:
        def short(k, key):
            return B[k][key]["weekday_good"]["shortfall"]
        fh.write("weekday shortfall: pooled & " + " & ".join(f"${short(k, 'pooled_certificate'):.3f}$" for k in NAMES) + "\\\\\n")
        fh.write(f"\\quad ACI, steps ${STEPS[0]:g}$ to ${STEPS[2]:g}$ & "
                 + " & ".join(f"${min(short(k, rule_key(g)) for g in STEPS[:3]):.3f}$--${max(short(k, rule_key(g)) for g in STEPS[:3]):.3f}$" for k in NAMES) + "\\\\\n")
        fh.write("\\quad 28 days within the state & " + " & ".join(f"${short(k, 'within_state'):.3f}$" for k in NAMES) + "\\\\\n")


if "--tables-only" in sys.argv:        # rewrite the table bodies from a stored feedback.json, without recomputing
    tables(json.load(open(os.path.join(OUT, "feedback.json"))))
    sys.exit(0)

out = {}
A_el = pd.read_csv(ELEC, header=None).to_numpy(float); tot_el = A_el.sum(1)

# ---------------------------------------------------------------- (A) Run S: the price of a floor
rows = []
for f in sorted(glob.glob(os.path.join(RES, "confirm4", "daily_col*.csv.gz"))):
    d = pd.read_csv(f); d["cert"] = d["cert_primary"].astype(str) == "True"
    if d.cert.sum() < 90:
        continue
    col = int(d.column.iloc[0]); S = M.C4.scores(A_el, tot_el, col)
    assert np.allclose(aci_day(S, 0.2)[0][28:], RO.aci_day_cover(S, np.full(len(S), 0.2))[28:])
    runs = {f"aci{round(100 * lv)}": aci_day(S, 1 - lv) for lv in LEVELS}
    runs.update({rule_key(g): aci_day(S, 0.2, g) for g in STEPS[1:]})
    for i, cert, cp, sp, wp in zip(d.day.to_numpy(), d.cert.to_numpy(), d.cov_primary.to_numpy(float), d["split_0.2"].to_numpy(float),
                                   d.width_primary.to_numpy(float)):
        if not cert:
            continue
        base = float(np.quantile(np.concatenate(S[:i]), 0.8))
        r = dict(column=col, day=int(i), cert=cp, split=sp, width_cert=wp, width_split=1.0)
        for k, (cv, th) in runs.items():
            r[k] = cv[i]; r[f"width_{k}"] = th[i] / base
        rows.append(r)
P = pd.DataFrame(rows); P["q"] = (P["day"] - 180) // 90
cols = ["cert", "split"] + [f"aci{round(100 * lv)}" for lv in LEVELS] + [rule_key(g) for g in STEPS[1:]]
gq = P.groupby(["column", "q"]).agg(n=("day", "size"), **{c: (c, "mean") for c in cols}); gq = gq[gq["n"] >= 45]


def ac1(frame, k):
    f2 = frame.sort_values("day"); a = f2[k].to_numpy(); ok = np.diff(f2["day"].to_numpy()) == 1
    return float(np.corrcoef(a[:-1][ok], a[1:][ok])[0, 1]) if ok.sum() >= 30 else np.nan


A = dict(series=int(P.column.nunique()), quarters=int(len(gq)), rules={})
for c in cols:
    w = P[f"width_{c}"]; fin = w.where(np.isfinite(w))
    A["rules"][c] = dict(coverage=float(P[c].mean()), coverage_series_median=float(P.groupby("column")[c].mean().median()),
                         quarters_below_080=float((gq[c] < 0.8).mean()), worst_quarter=float(gq[c].min()),
                         quarters_below_075=float((gq[c] < 0.75).mean()), quarter_sd=float(gq[c].std()),
                         threshold_vs_split_nominal_mean=float(fin.mean()), threshold_vs_split_nominal_median=float(w.median()),
                         share_unbounded=float(np.isinf(w).mean()),
                         threshold_sd_within_series=float(P.assign(w=fin).groupby("column").w.std().mean()),
                         lag1_autocorrelation=float(np.nanmean([ac1(fr, c) for _, fr in P.groupby("column")])))
A["rules"][rule_key(STEPS[0])] = A["rules"]["aci80"]
A["certificate_level_median"] = float(pd.concat([pd.read_csv(f, usecols=["column", "cert_primary", "level_primary"])
                                                 for f in sorted(glob.glob(os.path.join(RES, "confirm4", "daily_col*.csv.gz")))])
                                      .pipe(lambda x: x[x.cert_primary.astype(str) == "True"]).groupby("column").level_primary.median()
                                      .loc[sorted(P.column.unique())].median())
out["run_s"] = A

# ---------------------------------------------------------------- (B) a state the rules see, and one they do not
sets = [("electricity", A_el, os.path.join(RR, "state_menu"), ["--runs", os.path.join(RES, "confirm4"), "--drops", os.path.join(RR, "electricity_raw_drops.csv")],
         os.path.join(RR, "account_electricity")),
        ("traffic", None, os.path.join(RR, "traffic"), ["--drops", os.path.join(RR, "traffic_raw_drops.csv")], os.path.join(RR, "account_traffic")),
        ("isone", None, os.path.join(RR, "isone"), ["--calendar-only"], os.path.join(RR, "isone", "account"))]


def read_account(a):
    key = a["interval"]; p = a["rules"]["pooled"]

    def week(lab):
        x = a["sufficiency"][f"pooled|{lab}|the weekday"]
        return dict(shortfall=x["shortfall"], ci=x["ci"], mean_margin=x["state_margin"], worst_margin=min(x["cells"].values()) if x["cells"] else float("nan"))
    return dict(effect=a["effect"]["est"], ci=a["effect"][key], series=a["effect"]["n"], share_positive=a["effect"]["share_positive"],
                coverage_all=a["pooled_cov_all"]["est"], after_bad=p["bad"]["est"], after_bad_ci=p["bad"][key],
                after_good=p["good"]["est"], after_good_ci=p["good"][key], weekday_good=week("good"), weekday_bad=week("bad"))


B = {}
for name, Amat, menu, args, original in sets:
    if Amat is None:
        Amat = pd.read_csv(TRAF if name == "traffic" else ISONE, header=None).to_numpy(float)
    total = Amat.sum(1)
    o = json.load(open(os.path.join(original, "account.json")))
    B[name] = dict(interval=o["interval"], pooled_certificate=read_account(o),
                   state_certificate_weekday_good={k: o["sufficiency"]["state|good|the weekday"][k] for k in ("shortfall", "ci")})
    keys = [rule_key(g) for g in STEPS] + ["within_state"]
    with tempfile.TemporaryDirectory() as tmp:
        for k in keys:
            os.makedirs(os.path.join(tmp, k))
        for f in sorted(glob.glob(os.path.join(menu, "menu_col*.csv.gz"))):
            d = pd.read_csv(f); col = int(d.column.iloc[0]); S = M.C4.scores(Amat, total, col); days = d.day.to_numpy()
            bad = M.bad_states(S)
            assert (bad[days] == (d.bad.astype(str) == "True").to_numpy()).all()
            cov = {rule_key(g): aci_day(S, 0.2, g)[0] for g in STEPS}; cov["within_state"] = within_state(S, bad, 0.2)
            for k in keys:
                d["pooled_cov"] = cov[k][days]
                assert np.isfinite(d["pooled_cov"]).all()
                d.to_csv(os.path.join(tmp, k, os.path.basename(f)), index=False)
        for k in keys:
            acc_out = os.path.join(OUT, f"account_{k}_{name}")
            r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "revision_state_account.py"), os.path.join(tmp, k), acc_out] + args,
                               capture_output=True, text=True)
            assert r.returncode == 0, r.stderr[-800:]
            a = json.load(open(os.path.join(acc_out, "account.json")))
            assert a["interval"] == o["interval"] and a["common"] == o["common"] and a["effect"]["n"] == o["effect"]["n"]
            B[name][k] = read_account(a)
out["state_effect"] = B

# ---------------------------------------------------------------- (C) the synthetic study, coverage given the past
d = pd.read_csv(os.path.join(RES, "synthetic_validity_raw.csv")); C = {}
for (m, sc), c in d.groupby(["method", "scenario"]).cond_cov:
    C[f"{m} | {sc}"] = dict(median=float(c.median()), p05=float(c.quantile(0.05)), lowest=float(c.min()), below_level=float((c < 0.9).mean()))
out["synthetic"] = C
json.dump(out, open(os.path.join(OUT, "feedback.json"), "w"), indent=1)
tables(out)
print(json.dumps({k: out[k] for k in ("run_s", "state_effect")}, indent=1))
