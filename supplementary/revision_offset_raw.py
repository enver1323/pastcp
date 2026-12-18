"""The burn-in's raw drop behind the stated offset, per series: how much lower a 28-day window at the pooled level covered on
the burn-in's days in each state than on all its days (revision_state_menu.offsets before its factor 1.25 and rounding).
Needed for the sensitivity of the stated offset to its safety factor (revision_state_account.py --drops). Imports the rule
file without changing it.
Usage: python revision_offset_raw.py SUPPLEMENT_CODE DATA_FILE MENU_DIR OUT_CSV
"""
import glob
import os
import sys

import numpy as np
import pandas as pd

CODE, DATA, MENU, OUT = sys.argv[1:5]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revision_state_menu as R  # noqa: E402

R.load_helpers(CODE)
A = pd.read_csv(DATA, header=None).to_numpy(float)
total = A.sum(1)
cols = sorted(int(os.path.basename(f)[8:11]) for f in glob.glob(os.path.join(MENU, "menu_col*.csv.gz")))
rows = []
for c in cols:
    S = R.C4.scores(A, total, c)
    means = np.array([s.mean() for s in S])
    lab = np.array([R.W._level_label(means, i) for i in range(len(S))])
    phi, _ = R.C4.stated(S, lab, 0.2)
    bad = R.bad_states(S)
    mu_p = R.water_level(0.2, phi, 1.0, R.L1)
    level = 0.8 + (mu_p if mu_p == mu_p else 0.064)
    cov = np.array([np.mean(S[i] <= np.quantile(np.concatenate(S[i - 28:i]), level)) for i in range(57, R.BURN)])
    st = bad[57:R.BURN]
    r = dict(column=c)
    for s, name in ((False, "good"), (True, "bad")):
        r[f"drop_{name}"] = float(cov.mean() - cov[st == s].mean()) if (st == s).sum() >= 5 else np.nan
    rows.append(r)
pd.DataFrame(rows).to_csv(OUT, index=False)
print("done", len(rows))
