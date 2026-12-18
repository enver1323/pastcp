"""The fifth run's checks and predictions (traffic_protocol.md), computed exactly as written there.
Usage: python revision_traffic_checks.py MENU_DIR OUT
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

MENU, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
D = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(MENU, "menu_col*.csv.gz")))], ignore_index=True)
for k in ("bad", "pooled_cert", "offset_lo_cert", "offset_hi_cert", "state_cert"):
    D[k] = D[k].astype(str) == "True"
D["pooled_promise"] = 0.8
D["offset_hi_promise"] = 0.8
ARMS = {"pooled": ("pooled_cert", "pooled_cov", "pooled_promise"),
        "offset_lo": ("offset_lo_cert", "offset_lo_cov", "offset_lo_promise"),
        "offset_hi": ("offset_hi_cert", "offset_hi_cov", "offset_hi_promise"),
        "state": ("state_cert", "state_cov", "state_promise")}
qual = {a: set(D.groupby("column")[c].sum().pipe(lambda n: n[n >= 90].index)) for a, (c, _, _) in ARMS.items()}


def per_sensor(a, bad):
    cc, cv, pr = ARMS[a]
    c = D[D[cc] & D["column"].isin(qual[a]) & (D["bad"] == bad)]
    g = c.assign(m=c[cv] - c[pr]).groupby("column")["m"]
    t = pd.DataFrame({"mean": g.mean(), "sd": g.std(), "n": g.size(), "cov": c.groupby("column")[cv].mean()})
    t = t[t["n"] >= 20]
    t["sig"] = t["mean"] < -2 * t["sd"] / np.sqrt(t["n"])
    return t


out = {"sensors_scored": int(D["column"].nunique()), "qualifying": {a: len(q) for a, q in qual.items()}}
for a in ARMS:
    for bad, lab in ((False, "good"), (True, "bad")):
        t = per_sensor(a, bad)
        cc, cv, pr = ARMS[a]
        q = D[D["column"].isin(qual[a]) & (D["bad"] == bad)]
        out[f"{a}_{lab}"] = dict(sensors=len(t), share_certified=float(q[cc].mean()) if len(q) else None,
                                 promise_median=float(q.loc[q[cc], pr].median()) if q[cc].any() else None,
                                 coverage=float(q.loc[q[cc], cv].mean()) if q[cc].any() else None,
                                 below=int((t["mean"] < 0).sum()), significantly_below=int(t["sig"].sum()),
                                 margin_median=float(t["mean"].median()) if len(t) else None,
                                 margin_p5=float(t["mean"].quantile(0.05)) if len(t) else None)


def share_sig(a, lab):
    r = out[f"{a}_{lab}"]
    return r["significantly_below"] / r["sensors"] if r["sensors"] else float("nan")


checks = {"T1": share_sig("state", "good"), "T2": share_sig("state", "bad"), "T3": share_sig("offset_lo", "bad")}
out["checks"] = {k: dict(value=v, bar="<= 0.05", met=bool(v <= 0.05)) for k, v in checks.items()}
pg, pb = per_sensor("pooled", False), per_sensor("pooled", True)
p1 = float((pb["cov"] < 0.8).mean() - (pg["cov"] < 0.8).mean())
both = qual["state"] & qual["offset_lo"]
qb = D[D["column"].isin(both) & D["bad"]]
p2 = (float(qb["state_cert"].mean()), float(qb["offset_lo_cert"].mean()))
D = D.sort_values(["column", "day"])


def since_bad(g):
    res, last = [], None
    for d, b in zip(g["day"], g["bad"]):
        last = d if b else last
        res.append(np.nan if last is None else d - last)
    return pd.Series(res, index=g.index)


D["since"] = D.groupby("column", group_keys=False).apply(since_bad)
c = D[D["state_cert"] & D["column"].isin(qual["state"]) & ~D["bad"]]
m = c["state_cov"] - c["state_promise"]
p3 = (float(m[c["since"] == 1].mean()), float(m[(c["since"] >= 8) & (c["since"] <= 30)].mean()))
out["predictions"] = {"P1": dict(value=p1, bar=">= 0.10", met=bool(p1 >= 0.10)),
                      "P2": dict(state=p2[0], offset_lo=p2[1], met=bool(p2[0] < p2[1])),
                      "P3": dict(first_good_day=p3[0], days_8_30=p3[1], met=bool(p3[0] < p3[1]))}
json.dump(out, open(os.path.join(OUT, "traffic_checks.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
