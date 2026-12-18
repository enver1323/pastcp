"""Formats the accounts (account.json of revision_state_account.py) of the three data sets as the paper's tables, and adds the
sixth run's per-zone description. Formatting and description only: no check or estimand is defined here.
Usage: python revision_account_tables.py RESULTS_REVISION OUT
"""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revision_state_account as A  # noqa: E402

R, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
SETS = [("electricity", "Electricity clients", "account_electricity", "post hoc"),
        ("traffic", "Road traffic", "account_traffic", "rules fixed in advance"),
        ("isone", "New England zones", os.path.join("isone", "account"), "rules and checks fixed in advance")]
acc = {k: json.load(open(os.path.join(R, d, "account.json"))) for k, _, d, _ in SETS}
NAMES = {"pooled": "ignore", "offset_lo": "state, lower promise", "offset_hi": "state, raise level", "state": "certify",
         "runS": "Run~S (a label)"}


def num(x, d=3, sign=True):
    return "--" if x is None or x != x else (f"{x:+.{d}f}" if sign else f"{x:.{d}f}")


def est_ci(s, key):
    if s is None or s["est"] is None or s["est"] != s["est"]:
        return "--"
    return f"${num(s['est'])}$ {{\\scriptsize$({num(s[key][0])},{num(s[key][1])})$}}"


def pct(x):
    return "--" if x is None or x != x else f"{100 * x:.0f}\\%"


# --- Table: the account on three data sets
with open(os.path.join(OUT, "tab_account3_body.tex"), "w") as fh:
    for k, title, _, status in SETS:
        r = acc[k]
        key = r["interval"]
        e = r["effect"]
        fh.write(f"\\multicolumn{{8}}{{@{{}}l}}{{\\textbf{{{title}}} ({r['common']} series; {status}). State's effect of a bad day: "
                 f"${e['est']:.3f}$ $({e[key][0]:.3f},{e[key][1]:.3f})$, positive on {100 * e['share_positive']:.0f}\\% of series}}\\\\\n")
        for rule in ("pooled", "offset_lo", "offset_hi", "state", "runS"):
            if rule not in r["rules"]:
                continue
            x = r["rules"][rule]
            budget = {"pooled": "nothing", "offset_lo": f"{r['offset']['mean']:.3f}", "offset_hi": f"{r['offset']['mean']:.3f}", "state": "own past", "runS": "label gap"}[rule]
            tb = x["bad"]["truly_below"]
            tbs = "--" if tb["est"] is None else f"{100 * tb['est']:.0f}\\% {{\\scriptsize({100 * tb['ci'][0]:.0f}--{100 * tb['ci'][1]:.0f})}}"
            pm = x["bad"]["promise_median"]
            fh.write(f"\\quad {NAMES[rule]} & {budget} & {pct(x['bad']['share_certified'])} & {'none' if pm is None or pm != pm else f'{pm:.2f}'} & "
                     f"{est_ci(x['good'], key)} & {est_ci(x['bad'], key)} & {est_ci(x['parity'], key)} & {tbs}\\\\\n")
        if k != SETS[-1][0]:
            fh.write("\\addlinespace[3pt]\n")

# --- Body table: the effect of a bad day on three data sets (estimates, with intervals on a second line)
with open(os.path.join(OUT, "tab_effect_body.tex"), "w") as fh:
    def row(label, est, ci=None, fmt="%+.3f"):
        fh.write(label + " & " + " & ".join(est(acc[k]) for k, _, _, _ in SETS) + "\\\\\n")
        if ci:
            fh.write(" & " + " & ".join("{\\scriptsize$(%s,%s)$}" % tuple(fmt % v for v in ci(acc[k], acc[k]["interval"])) for k, _, _, _ in SETS)
                     + "\\\\\\addlinespace[1pt]\n")
    row("effect of a bad day, pooled", lambda r: f"${r['effect']['est']:.3f}$", lambda r, key: r["effect"][key], fmt="%.3f")
    FB = os.path.join(R, "feedback")        # rows written by revision_feedback.py (rounds 8 and 9): coverage by state for rules that use it
    if os.path.exists(os.path.join(FB, "tab_effect_rules_body.tex")):
        fh.write(open(os.path.join(FB, "tab_effect_rules_body.tex")).read())
    row("stated offset: unpaid part", lambda r: f"${r['unpaid']['est']:+.3f}$")
    if os.path.exists(os.path.join(FB, "tab_effect_weekday_body.tex")):
        fh.write("\\midrule\n" + open(os.path.join(FB, "tab_effect_weekday_body.tex")).read())

# --- Table: sensitivity of the stated offset to its safety factor (electricity, traffic)
with open(os.path.join(OUT, "tab_factor_body.tex"), "w") as fh:
    for k, title, _, _ in SETS[:2]:
        r = acc[k]
        key = r["interval"]
        fh.write(f"\\multicolumn{{7}}{{@{{}}l}}{{\\textbf{{{title}}}}}\\\\\n")
        for f, s in r["factors"].items():
            tb = s["truly_below"]
            fh.write(f"\\quad {f} & {s['offset_mean']:.3f} & {s['promise_median']:.2f} & {est_ci(s['unpaid'], key)} & {pct(s['share_exceeded'])} & "
                     f"{est_ci(s, key)} & {pct(tb['est'])}\\\\\n")
        if k == "electricity":
            fh.write("\\addlinespace[3pt]\n")

# --- Table: the ladder of shortfalls
LADDER = [("none|all|the previous day was bad", "no state", "the previous day was bad"),
          ("none|all|a second or later bad day in a row", "no state", "a second or later bad day in a row"),
          ("state|good|days since the last bad day", "one-day state, after a good day", "days since the last bad day"),
          ("state|good|the weekday", "one-day state, after a good day", "the weekday"),
          ("state|bad|a run of bad days", "one-day state, after a bad day", "a run of bad days"),
          ("state|bad|the weekday", "one-day state, after a bad day", "the weekday")]
with open(os.path.join(OUT, "tab_ladder_body.tex"), "w") as fh:
    for key, state, ref in LADDER:
        cells = []
        for k, _, _, _ in SETS:
            s = acc[k]["sufficiency"][key]
            cells.append("--" if s["shortfall"] != s["shortfall"] else f"${s['shortfall']:.3f}$ {{\\scriptsize$({s['ci'][0]:.3f},{s['ci'][1]:.3f})$}}")
        fh.write(f"{state} & {ref} & " + " & ".join(cells) + "\\\\\n")

# --- Sixth run: checks
ck = json.load(open(os.path.join(R, "isone", "account", "checks.json")))
r = acc["isone"]
K = "ci_cal"
RR, SS = r["rules"], r["sufficiency"]


def iv(s):
    return "--" if s["est"] != s["est"] else f"${num(s['est'])}$ $({num(s[K][0])},{num(s[K][1])})$"


uncomputable_p3 = not np.isfinite(SS["state|bad|a run of bad days"]["shortfall"])
rows = [("C1", "the state's effect, lower end above $0.02$", iv(r["effect"]), ck["C1"]["met"]),
        ("C2", "stated, lower promise: margin after good days", iv(RR["offset_lo"]["good"]), None),
        ("", "\\quad margin after bad days", iv(RR["offset_lo"]["bad"]), None),
        ("", "\\quad parity; all three lower ends above 0", iv(RR["offset_lo"]["parity"]), ck["C2"]["met"]),
        ("C3", "stated, raised level: margin after good days", iv(RR["offset_hi"]["good"]), None),
        ("", f"\\quad margin after bad days ({RR['offset_hi']['bad']['n']} zone enters)", iv(RR["offset_hi"]["bad"]), None),
        ("", "\\quad parity; all three lower ends above 0", iv(RR["offset_hi"]["parity"]), ck["C3"]["met"]),
        ("C4", "certified: margin after good days", iv(RR["state"]["good"]), None),
        ("", "\\quad margin after bad days (no bad day certified)", iv(RR["state"]["bad"]), None),
        ("", "\\quad parity; all three lower ends above 0", iv(RR["state"]["parity"]), ck["C4"]["met"]),
        ("P1", "ignoring fails parity: upper end below 0", iv(RR["pooled"]["parity"]), ck["P1"]["met"]),
        ("P2", "the stated offset covers the effect: unpaid part, upper end below 0", iv(r["unpaid"]), ck["P2"]["met"]),
        ("P3", "one-day state's largest shortfall under half that of no state",
         f"${SS['state|good|days since the last bad day']['shortfall']:.3f}$ (good days only) vs ${SS['none|all|the previous day was bad']['shortfall']:.3f}$",
         False if uncomputable_p3 else ck["P3"]["met"])]
with open(os.path.join(OUT, "tab_isone_checks_body.tex"), "w") as fh:
    for c, what, val, met in rows:
        m = "" if met is None else ("met" if met else ("not met$^\\ast$" if c == "P3" and uncomputable_p3 else "not met"))
        fh.write(f"{c} & {what} & {val} & {m}\\\\\n")

# --- Sixth run: each zone (description)
ZONES = ["CT", "ME", "NEMASSBOST", "NH", "RI", "SEMASS", "VT", "WCMASS"]
D, rules = A.load(os.path.join(R, "isone"))
B = A.Blocks(D)
rng = np.random.default_rng(A.SEED)
W = np.column_stack([np.ones(B.nb)] + [np.bincount(rng.integers(0, B.nb, B.nb), minlength=B.nb).astype(float) for _ in range(A.R_BOOT)])
pc, bad = D["pooled_cert"].to_numpy(), D["bad"].to_numpy()
E = A.means(B.sums(D["pooled_cov"], pc), W) - A.means(B.sums(D["pooled_cov"], pc & bad), W)
m_good = A.means(B.sums(D["pooled_cov"] - 0.8, pc & ~bad), W)
m_bad = A.means(B.sums(D["pooled_cov"] - 0.8, pc & bad), W)
g = D.groupby("column")
first = g.first()
zone_rows = []
with open(os.path.join(OUT, "tab_isone_zones_body.tex"), "w") as fh:
    for i, c in enumerate(B.series):
        d = D[D["column"] == c]
        a_bad = d.loc[d["bad"], "alpha_s"].iloc[0] if d["bad"].any() else np.nan
        lo_m = float(m_bad[i, 0] + first.loc[c, "c0_bad"])
        row = dict(zone=ZONES[int(c)], bad_share=float(d["bad"].mean()), phi=float(first.loc[c, "phi"]), phi_bad=float(first.loc[c, "phi_bad"]), c0=float(first.loc[c, "c0_bad"]),
                   effect=float(E[i, 0]), effect_ci=A.ci(E[i, 1:]), pooled_good=float(m_good[i, 0]), pooled_bad=float(m_bad[i, 0]), pooled_bad_ci=A.ci(m_bad[i, 1:]),
                   offset_lo_bad=lo_m, level_after_bad=None if a_bad != a_bad else float(1 - a_bad),
                   state_good_certified=float(d.loc[~d["bad"], "state_cert"].mean()), state_bad_certified=float(d.loc[d["bad"], "state_cert"].mean()),
                   offset_hi_bad_certified=float(d.loc[d["bad"], "offset_hi_cert"].mean()))
        zone_rows.append(row)
        fh.write(f"{row['zone']} & {100 * row['bad_share']:.0f}\\% & {row['phi']:.1f} / {row['phi_bad']:.1f} & {row['c0']:.2f} & "
                 f"${row['effect']:.3f}$ {{\\scriptsize$({row['effect_ci'][0]:.3f},{row['effect_ci'][1]:.3f})$}} & ${row['pooled_good']:+.3f}$ & "
                 f"${row['pooled_bad']:+.3f}$ {{\\scriptsize$({row['pooled_bad_ci'][0]:+.3f},{row['pooled_bad_ci'][1]:+.3f})$}} & ${row['offset_lo_bad']:+.3f}$ & "
                 f"{'none' if row['level_after_bad'] is None else format(row['level_after_bad'], '.2f')}\\\\\n")
json.dump(zone_rows, open(os.path.join(OUT, "isone_zones.json"), "w"), indent=1)
# --- Body tables (restructured version): the ladder's two rows under the effect, and the simulation after bad periods
import re
lad = [l.split(" & ") for l in open(os.path.join(OUT, "tab_ladder_body.tex")).read().strip().split("\n")]
def two_lines(label, cells):
    est = [re.match(r"(\$[^$]*\$)", c.strip()).group(1) for c in cells]
    ci = [re.search(r"(\{\\scriptsize\$[^$]*\$\})", c).group(1) for c in cells]
    return label + " & " + " & ".join(est) + "\\\\\n & " + " & ".join(ci) + "\\\\\\addlinespace[1pt]\n"
since = next(r for r in lad if r[0].startswith("one-day state, after a good day") and "days since" in r[1])
week = next(r for r in lad if r[0].startswith("one-day state, after a good day") and "weekday" in r[1])
sim = [l.rstrip("\\").split(" & ") for l in open(os.path.join(R, "sim2", "tab_sim_body.tex")).read().strip().split("\n")]
with open(os.path.join(OUT, "tab_sim_compact_body.tex"), "w") as fh:
    for w in dict.fromkeys(r[0] for r in sim):
        good = next(r for r in sim if r[0] == w and r[1] == "good"); bad = next(r for r in sim if r[0] == w and r[1] == "bad")
        worst = max(good[4], bad[4], key=lambda c: float(c.replace("\\%", "")))
        name = w.replace("drift $\\times", "stated drift $\\times").replace("grow", "effect grows")
        fh.write(f"{name} & {bad[6]} & {bad[7]} & {bad[8]} & {worst}\\\\\n")
print(open(os.path.join(OUT, "tab_sim_compact_body.tex")).read())

for f in ("tab_effect_body.tex", "tab_account3_body.tex", "tab_factor_body.tex", "tab_ladder_body.tex", "tab_isone_checks_body.tex", "tab_isone_zones_body.tex"):
    print("==", f)
    print(open(os.path.join(OUT, f)).read())
