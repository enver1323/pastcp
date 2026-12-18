"""Reproduce the paper's synthetic study (Table "synthetic drift", Figure 5) with this package alone, and compare each past's
coverage given the past with the stored values.

    python scripts/reproduce_synthetic.py OUT [--reps 500] [--stored synthetic_validity_raw.csv]

Scores N(m_j, 1), J = 100 periods of b = 1000, alpha = delta = 0.1, 500 pasts per world, seeds 1000 + world index.
"""
import argparse
import json
import os

import numpy as np
import pandas as pd
from scipy import stats

import whatpast as wp

WORLDS = ["stationary", "steady", "oscillating", "random walk", "late break"]


def rules(P, m, a=0.1, delta=0.1):
    b = len(P[0])
    allx = np.concatenate(P)
    last5 = np.concatenate(P[-5:])
    return {"Split": wp.baselines.split_conformal(P, a),
            "Window(5)": wp.baselines.window(P, a, 5),
            "NexCP": wp.baselines.nexcp(P, a, rho=0.9),
            "ACI": wp.baselines.aci_periods(P, a, gamma=0.005 * b / 100, K=5, update="mean", quantile_method="higher", low=-np.inf)[0][-1],
            "Lepski window": wp.baselines.lepski_window(P, a, delta)[0],
            "PAC split": wp.baselines.pac_split(allx, a, delta),
            "PAC window(5)": wp.baselines.pac_split(last5, a, delta),
            "WF (oracle costs)": wp.WaterFilling(a, delta, wp.simulate.true_costs(m), constant="theorem7").certify(P).threshold,
            "SD-WF (M=2)": wp.SDWF(a, delta, M=2.0).certify(P).threshold,
            "SD-WF+ (M=2)": wp.SDWFPlus(a, delta, M=2.0).certify(P).threshold}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--reps", type=int, default=500)
    ap.add_argument("--stored", default=None, help="the supplement's results/synthetic_validity_raw.csv, to compare with")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = []
    for si, world in enumerate(WORLDS):
        rng = np.random.default_rng(1000 + si)
        for r in range(a.reps):
            P, m = wp.simulate.simulate_past(world, 100, 1000, rng)
            for meth, q in rules(P, m).items():
                rows.append((world, r, meth, wp.simulate.coverage_given_past(q, m[-1]), q - (m[-1] + stats.norm.ppf(0.9))))
    syn = pd.DataFrame(rows, columns=["scenario", "rep", "method", "cond_cov", "excess"])
    syn.to_csv(os.path.join(a.out, "synthetic_raw.csv.gz"), index=False)
    summ = syn.groupby(["scenario", "method"]).agg(fail=("cond_cov", lambda c: float(np.mean(c < 0.9))), median_cov=("cond_cov", "median")).reset_index()
    summ.to_csv(os.path.join(a.out, "synthetic_summary.csv"), index=False)
    out = dict(pasts=len(syn) // 10)
    if a.stored:
        st = pd.read_csv(a.stored)
        mg = syn.merge(st, on=["scenario", "rep", "method"], suffixes=("", "_stored"))
        out.update(compared=len(mg), cond_cov_max_abs_diff=float((mg.cond_cov - mg.cond_cov_stored).abs().max()),
                   identical=int((mg.cond_cov == mg.cond_cov_stored).sum()))
    print(summ.pivot(index="method", columns="scenario", values="fail").round(3).to_string())
    json.dump(out, open(os.path.join(a.out, "synthetic_check.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
