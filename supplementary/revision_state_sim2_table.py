"""Table 17 from the simulation's files (revision_state_sim2.py). Failure shares are over all pasts whose target is in the
state (certified and below the promise); intervals are Wilson 95%.
Usage: python revision_state_sim2_table.py SIM_DIR OUT
"""
import glob
import math
import os
import sys

import pandas as pd

SIM, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)


def wilson(k, n, z=1.96):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, c - h), c + h


order = ["m0.5", "m1", "m2", "m4", "grow"]
label = {"m0.5": "drift $\\times0.5$", "m1": "drift $\\times1$", "m2": "drift $\\times2$", "m4": "drift $\\times4$", "grow": "grow"}
d = pd.concat([pd.read_csv(f) for f in glob.glob(os.path.join(SIM, "sim2_*.csv"))], ignore_index=True)
for k in ("state", "pooled_cert", "state_cert", "offset_lo_cert", "offset_hi_cert"):
    d[k] = d[k].astype(str) == "True"
lines, tex = [], []
for w in order:
    for s in (False, True):
        g = d[(d.world == w) & (d.state == s)]
        if not len(g):
            continue
        n = len(g)
        prom = 1 - g["alpha"]
        f_state = int((g.state_cert & (g.state_cov_state < prom)).sum())
        f_past = int((g.state_cert & (g.state_cov_past < prom)).sum())
        f_pool = int((g.pooled_cert & (g.pooled_cov_state < 0.8)).sum())
        f_lo = int((g.offset_lo_cert & (g.pooled_cov_state < g.offset_lo_promise)).sum())
        f_hi = int((g.offset_hi_cert & (g.offset_hi_cov_state < 0.8)).sum())
        lo, hi = wilson(f_state, n)
        lines.append(f"{w} {'bad' if s else 'good'}: n {n}; certified {g.state_cert.mean():.2f}; promise median {prom[g.state_cert].median():.2f}; "
                     f"fail given state {f_state / n:.3f} ({lo:.3f}-{hi:.3f}); given past {f_past / n:.3f}; pooled {f_pool / n:.3f}; "
                     f"offset_lo {f_lo / n:.3f}; offset_hi {f_hi / n:.3f} (certified {g.offset_hi_cert.mean():.2f}); P(D0<-0.02) {(g.D0 < -0.02).mean():.3f}")
        tex.append(f"{label[w]} & {'bad' if s else 'good'} & {100 * g.state_cert.mean():.0f}\\% & {prom[g.state_cert].median():.2f} & "
                   f"{100 * f_state / n:.1f}\\% & {100 * f_past / n:.1f}\\% & {100 * f_pool / n:.1f}\\% & {100 * f_lo / n:.1f}\\% & {100 * f_hi / n:.1f}\\%\\\\")
open(os.path.join(OUT, "tab_sim_body.tex"), "w").write("\n".join(tex) + "\n")
open(os.path.join(OUT, "sim2_summary.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
