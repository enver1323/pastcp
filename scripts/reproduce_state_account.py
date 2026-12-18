"""Reproduce the rules of the paper's account of the state's effect (pooled, stated offset, certificate given the state)
with this package alone, and compare them day by day with the stored rule files.

    python scripts/reproduce_state_account.py DATA_FILE MENU_DIR OUT [--first N]

DATA_FILE  the hourly matrix the rule files were computed on (electricity, road traffic or the New England zones)
MENU_DIR   the stored rule files (menu_col*.csv.gz)

Inputs stated from each series' 180-day burn-in, which then carries no weight: dispersion phi (1.25 x plug-in), per state
phi_s, each state's share, the weekly cycle's amplitude g and the stated offsets c0(s). All rules: delta = 0.1, drift 3e-4
per day, allowance 0.05; the state: more than 20% of the previous day's scores above the 0.88-quantile of the 28 days before.
"""
import argparse
import glob
import json
import os

import numpy as np
import pandas as pd

import whatpast as wp

BURN, DRIFT, SIG, DELTA = 180, 3e-4, 0.05, 0.1


def rules_for(S):
    lab = wp.plugins.previous_level_labels(S)
    phi, _ = wp.plugins.stated_from_burn_in(S[:BURN], lab[:BURN], 0.2)
    bad = wp.plugins.bad_day_states(S)
    g = wp.plugins.cycle_amplitude(S[:BURN])
    burn_places = np.arange(29, BURN) % 7
    shares, extras, phis = {}, {}, {}
    for s in (False, True):
        sel = bad[29:BURN] == s
        shares[s] = max(float(np.mean(sel)), 1e-3)
        extras[s] = g * (wp.imbalance(np.ones(int(sel.sum())), burn_places[sel]) if sel.sum() else 1.0)
        phis[s] = wp.plugins.state_dispersion(S[:BURN], bad[:BURN], s, phi, first=29)
    state = wp.StateCertificate.plan(shares, phis, DRIFT, DELTA, allowance=SIG, extras=extras, cycle=g)
    mu_p = wp.plan_water_level(0.2, phi, DRIFT, DELTA, allowance=SIG)
    c0 = wp.plugins.stated_offsets(S[:BURN], bad[:BURN], 0.8 + (mu_p if mu_p == mu_p else 0.064), state_values=(False, True))
    pooled = wp.StatedDrift(0.2, DELTA, DRIFT, dispersion=phi, allowance=SIG, cycle=g, water_level=mu_p) if mu_p == mu_p else None
    raised = {}
    for s in (False, True):
        if c0[s] == c0[s] and 0.2 - c0[s] >= 0.05:
            mu = wp.plan_water_level(0.2 - c0[s], phi, DRIFT, DELTA, allowance=SIG)
            raised[s] = wp.StatedDrift(0.2 - c0[s], DELTA, DRIFT, dispersion=phi, allowance=SIG, cycle=g, water_level=mu) if mu == mu else None
        else:
            raised[s] = None
    return bad, pooled, raised, state, c0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("menu")
    ap.add_argument("out")
    ap.add_argument("--first", type=int, default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    A = pd.read_csv(a.data, header=None).to_numpy(float)
    total = A.sum(1)
    files = sorted(glob.glob(os.path.join(a.menu, "menu_col*.csv.gz")))[:a.first]
    cmp = {k: dict(days=0, cert_agree=0, certified=0, level_max=0.0, cov_max=0.0) for k in ("pooled", "offset_hi", "state")}
    states_agree, days_total = 0, 0
    for f in files:
        d = pd.read_csv(f)
        col = int(d.column.iloc[0])
        S = wp.forecast.column_scores(A, col, total=total)
        bad, pooled, raised, state, c0 = rules_for(S)
        places = np.arange(len(S)) % 7
        for _, r in d.iterrows():
            i = int(r.day)
            s = bool(bad[i])
            days_total += 1
            states_agree += int(s == (str(r.bad) == "True"))
            past, pl = S[BURN:i], places[BURN:i]
            got = {}
            got["pooled"] = pooled.certify(past, places=pl) if (pooled and i > BURN) else None
            got["offset_hi"] = raised[s].certify(past, places=pl) if (raised[s] and i > BURN) else None
            got["state"] = state.certify(past, bad[BURN:i], s, places=pl) if i > BURN else None
            for k, c in got.items():
                stored = str(r.get(f"{k}_cert", False)) == "True"
                ok = bool(c is not None and c.certified)
                x = cmp[k]
                x["days"] += 1
                x["cert_agree"] += int(ok == stored)
                if ok and stored:
                    x["certified"] += 1
                    x["level_max"] = max(x["level_max"], abs(round(c.level, 6) - float(r[f"{k}_level"])))
                    x["cov_max"] = max(x["cov_max"], abs(round(c.covers(S[i]), 6) - float(r[f"{k}_cov"])))
    out = dict(series=len(files), days=days_total, states_agree=states_agree, rules=cmp)
    json.dump(out, open(os.path.join(a.out, "state_account_check.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
