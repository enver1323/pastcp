"""Reproduce the paper's Run S (the stated-drift certificate on the UCI electricity clients) with this package alone, and
compare it day by day with the stored daily files of the run.

    python scripts/reproduce_run_s.py ELECTRICITY_FILE RUN_S_DIR OUT [--first N]

ELECTRICITY_FILE  the hourly client matrix (electricity.txt.gz of the LSTNet release: 26,304 hours x 321 clients)
RUN_S_DIR         the run's stored daily files (daily_col*.csv.gz, in the supplement's results/confirm4)
Rule (fixed before the run): alpha = 0.2, delta = 0.1, drift 3e-4 per day, allowance 0.05, dispersion and label gap stated
from each series' first 180 scored days (1.25 x plug-in, rounded up), days 180.. evaluated.
"""
import argparse
import glob
import json
import os

import numpy as np
import pandas as pd

import whatpast as wp

BURN, ALPHA, DELTA, DRIFT, SIG = 180, 0.2, 0.1, 3e-4, 0.05


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("runs")
    ap.add_argument("out")
    ap.add_argument("--first", type=int, default=None, help="only the first N series")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    A = pd.read_csv(a.data, header=None).to_numpy(float)
    total = A.sum(1)
    files = sorted(glob.glob(os.path.join(a.runs, "daily_col*.csv.gz")))[:a.first]
    rows, days = [], []
    for f in files:
        d = pd.read_csv(f)
        col = int(d.column.iloc[0])
        S = wp.forecast.column_scores(A, col, total=total)
        lab = wp.plugins.previous_level_labels(S)
        phi, gap = wp.plugins.stated_from_burn_in(S[:BURN], lab[:BURN], ALPHA)
        rule = wp.StatedDrift(ALPHA, DELTA, DRIFT, dispersion=phi, label_gap=gap, allowance=SIG) if np.isfinite(gap) else None
        for _, r in d.iterrows():
            i = int(r.day)
            c = rule.certify(S[:i], labels=lab[:i]) if rule else None
            ok = bool(c is not None and c.certified)
            days.append(dict(column=col, day=i, cert=ok, cert_stored=str(r.cert_primary) == "True",
                             level=round(c.level, 5) if ok else np.nan, level_stored=r.level_primary,
                             cov=round(c.covers(S[i]), 5) if ok else np.nan, cov_stored=r.cov_primary))
        rows.append(dict(column=col, phi=phi, gap=gap, phi_stored=float(d.phi.iloc[0]), gap_stored=float(d.gap.iloc[0])))
    D, R = pd.DataFrame(days), pd.DataFrame(rows)
    both = D[D.cert & D.cert_stored]
    out = dict(series=len(R), days=len(D),
               stated_bounds_equal=int(((R.phi == R.phi_stored) & ((R.gap == R.gap_stored) | (~np.isfinite(R.gap) & ~np.isfinite(R.gap_stored)))).sum()),
               certification_agrees=int((D.cert == D.cert_stored).sum()), certified_days=int(D.cert.sum()),
               level_max_abs_diff=float((both.level - both.level_stored).abs().max()) if len(both) else None,
               coverage_max_abs_diff=float((both["cov"] - both.cov_stored).abs().max()) if len(both) else None)
    # the run's headline numbers, recomputed from the package's own days
    D["q"] = (D.day - BURN) // 90
    qual = D[D.cert].groupby("column").size()
    qual = qual[qual >= 90].index
    q = D[D.cert & D["column"].isin(qual)].groupby(["column", "q"]).agg(n=("day", "size"), cov=("cov", "mean"))
    q = q[q.n >= 45]
    out.update(qualifying_series=int(len(qual)), quarters=int(len(q)), quarters_below_080=float((q["cov"] < 0.8).mean()),
               median_level=float(D[D.cert & D["column"].isin(qual)].groupby("column")["level"].median().median()))
    D.to_csv(os.path.join(a.out, "run_s_days.csv.gz"), index=False)
    json.dump(out, open(os.path.join(a.out, "run_s_check.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
