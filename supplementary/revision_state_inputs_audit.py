"""Are Run S's stated inputs right within each state? (round 5; post hoc). On the 311 client series, after the burn-in:
  dispersion  Run S's plug-in on all later days, and on the later days of each state alone, against the stated phi;
  drift       at a fixed threshold (the 0.88-quantile of the series' later scores), the coverage of 28-day blocks, using only
              the days of a set (all, good, bad; at least 5 a block); the mean absolute difference of blocks six apart less that
              of adjacent blocks (which removes the noise floor), over the 140 days between, against the stated Delta.
Also compares each state's plug-in with the dispersion the round-5 rule states for that state (phi_s, read from MENU_DIR).
Writes inputs_within_states.csv and prints the summary. Usage: python revision_state_inputs_audit.py SUPPLEMENT_CODE DATA OUT MENU_DIR
"""
import glob
import os
import sys

import numpy as np
import pandas as pd

CODE, DATA, OUT, MENU = sys.argv[1:5]
sys.path.insert(0, os.path.abspath(CODE))
import whatpast_experiments as W  # noqa: E402
import confirmation4 as C4  # noqa: E402

BURN, DELTA = 180, 3e-4
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revision_state_menu import bad_states  # noqa: E402


def drift_rate(cov, days, keep, block=28):
    b = (days - BURN) // block
    m = pd.Series(cov[keep]).groupby(b[keep]).agg(["mean", "size"])
    m = m[m["size"] >= 5]["mean"]
    m = m.reindex(range(int(b.max()) + 1))
    d1 = np.nanmean(np.abs(m.values[1:] - m.values[:-1]))
    d6 = np.nanmean(np.abs(m.values[6:] - m.values[:-6]))
    return (d6 - d1) / (5 * block)


os.makedirs(OUT, exist_ok=True)
A = pd.read_csv(DATA, header=None).to_numpy(float)
total = A.sum(1)
cols = sorted(int(os.path.basename(f)[9:12]) for f in glob.glob(os.path.join(CODE, "results", "confirm4", "daily_col*.csv.gz")))
rows = []
for c in cols:
    S = C4.scores(A, total, c)
    J = len(S)
    means = np.array([s.mean() for s in S])
    lab = np.array([W._level_label(means, i) for i in range(J)])
    phi, _ = C4.stated(S, lab, 0.2)
    bad = bad_states(S)
    later = np.arange(BURN, J)
    r = dict(column=c, phi=phi)
    for name, keep in (("all", np.ones(len(later), bool)), ("good", ~bad[later]), ("bad", bad[later])):
        r[f"phi_{name}"] = W.dispersion([S[i] for i in later[keep]], recent=None) if keep.sum() >= 30 else np.nan
    u = np.quantile(np.concatenate([S[i] for i in later]), 0.88)
    cov = np.array([np.mean(S[i] <= u) for i in later])
    for name, keep in (("all", np.ones(len(later), bool)), ("good", ~bad[later]), ("bad", bad[later])):
        r[f"drift_{name}"] = drift_rate(cov, later, keep)
    rows.append(r)
d = pd.DataFrame(rows)
ph = pd.concat([pd.read_csv(f, usecols=["column", "phi_good", "phi_bad"], nrows=1) for f in sorted(glob.glob(os.path.join(MENU, "menu_col*.csv.gz")))])
d = d.merge(ph.rename(columns={"phi_good": "stated_good", "phi_bad": "stated_bad"}), on="column", how="left")
d.to_csv(os.path.join(OUT, "inputs_within_states.csv"), index=False)
for name in ("all", "good", "bad"):
    print(f"{name:4s}: plug-in phi median {d[f'phi_{name}'].median():.2f}, above the pooled stated phi in {100 * (d[f'phi_{name}'] > d.phi).mean():.0f}% of series; "
          f"drift at the threshold median {d[f'drift_{name}'].median():.2e} per day, above the stated 3e-4 in {100 * (d[f'drift_{name}'] > DELTA).mean():.0f}% of series")
print(f"stated phi (pooled) median {d.phi.median():.2f}")
for name in ("good", "bad"):
    ok = d[f"stated_{name}"].notna()
    print(f"{name}: stated phi_s median {d.loc[ok, f'stated_{name}'].median():.2f}; the later plug-in in that state above it in "
          f"{100 * (d.loc[ok, f'phi_{name}'] > d.loc[ok, f'stated_{name}']).mean():.0f}% of {int(ok.sum())} series")
