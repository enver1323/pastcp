"""Sixth run: the checks and predictions of isone_protocol.md, read from account.json (revision_state_account.py with
--calendar-only), exactly as written there. A quantity that cannot be computed counts as not met.
Usage: python isone_checks.py ACCOUNT_DIR
"""
import json
import os
import sys

A = sys.argv[1]
r = json.load(open(os.path.join(A, "account.json")))
K = "ci_cal"


def lo(x):
    return None if x is None or x.get(K) is None else x[K][0]


def hi(x):
    return None if x is None or x.get(K) is None else x[K][1]


def above(*vals, bar=0.0):
    return all(v is not None and v == v and v > bar for v in vals)


def below(*vals, bar=0.0):
    return all(v is not None and v == v and v < bar for v in vals)


R, S = r["rules"], r["sufficiency"]
within = max(S["state|good|days since the last bad day"]["shortfall"], S["state|bad|a run of bad days"]["shortfall"])
none = S["none|all|the previous day was bad"]["shortfall"]
out = {
    "C1": dict(what="the state's effect of a bad day: lower end of the interval above 0.02", value=[r["effect"]["est"], r["effect"][K]],
               met=above(lo(r["effect"]), bar=0.02)),
    "C2": dict(what="stated offset, lower promise: margins after good and bad days and parity, lower ends above 0",
               value=[R["offset_lo"]["good"][K], R["offset_lo"]["bad"][K], R["offset_lo"]["parity"][K]],
               met=above(lo(R["offset_lo"]["good"]), lo(R["offset_lo"]["bad"]), lo(R["offset_lo"]["parity"]))),
    "C3": dict(what="stated offset, raised level: margins after good and bad days and parity, lower ends above 0",
               value=[R["offset_hi"]["good"][K], R["offset_hi"]["bad"][K], R["offset_hi"]["parity"][K]],
               met=above(lo(R["offset_hi"]["good"]), lo(R["offset_hi"]["bad"]), lo(R["offset_hi"]["parity"]))),
    "C4": dict(what="certificate given the state: margins after good and bad days and parity, lower ends above 0",
               value=[R["state"]["good"][K], R["state"]["bad"][K], R["state"]["parity"][K]],
               met=above(lo(R["state"]["good"]), lo(R["state"]["bad"]), lo(R["state"]["parity"]))),
    "P1": dict(what="ignoring the state fails parity: upper end of the interval below 0", value=[R["pooled"]["parity"]["est"], R["pooled"]["parity"][K]],
               met=below(hi(R["pooled"]["parity"]))),
    "P2": dict(what="the stated offset covers the state's effect on average: upper end of the unpaid part below 0",
               value=[r["unpaid"]["est"], r["unpaid"][K]], met=below(hi(r["unpaid"]))),
    "P3": dict(what="the one-day state's largest shortfall (days since a bad day; a run of bad days) is under half the shortfall of no state",
               value=[within, none], met=bool(within < 0.5 * none)),
}
json.dump(out, open(os.path.join(A, "checks.json"), "w"), indent=1)
for k, v in out.items():
    print(k, "MET" if v["met"] else "NOT MET", "|", v["what"], "|", v["value"])
