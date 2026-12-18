"""Revision analysis 3: a direct check of Theorem 1 in its general form (fixed weights, days as observations).

Days of b = 24 scores that share a Gaussian shock (variance share TAU2) and drift by ETA standard deviations a day; target
level 0.8, delta = 0.1. The displacement of the day k back at the target's 0.8-quantile is known exactly and used as cost;
the dispersion phi of a day's miss share at that threshold is computed by quadrature. A uniform window of K days gets the
margin of Theorem 1: mean cost + r / K, with r the smaller of the two radii of the theorem. Reports the share of 4,000
pasts in which the threshold covers less than 0.8 of the target day's law, and the margin that 90 % of pasts need.

    python revision_general_check.py [output dir]
"""
import csv, math, os, sys
import numpy as np
from scipy.special import ndtr, ndtri

ALPHA, DELTA, B, TAU2, ETA, NPAST = 0.2, 0.1, 24, 0.06, 0.001, 4000
P = 1 - ALPHA; ZP = float(ndtri(P)); L = math.log(1 / DELTA); SE = math.sqrt(1 - TAU2)
GX, GW = np.polynomial.hermite_e.hermegauss(80); GW = GW / GW.sum()


def dispersion(off):
    pc = ndtr((off - math.sqrt(TAU2) * GX) / SE); G = float((GW * pc).sum())
    var = float((GW * (pc - G) ** 2).sum()) + float((GW * pc * (1 - pc)).sum()) / B
    return B * var / (G * (1 - G))


def main(out):
    rng = np.random.default_rng(11); rows = []
    for K in (28, 56, 112):
        k = np.arange(1, K + 1); D = ndtr(ZP + k * ETA) - P; phi = max(dispersion(ZP + kk * ETA) for kk in k)
        S = min(float(np.sum(ALPHA + D)), K / 4)
        r1 = math.sqrt(2 * L * S); rho = L * (ALPHA + D.max()) / 3; r2 = rho + math.sqrt(rho ** 2 + 2 * L * phi * S / B)
        r = min(r1, r2); m = float(D.mean()) + r / K; cov = np.empty(NPAST)
        for i in range(NPAST):
            X = (-k * ETA)[:, None] + rng.normal(0, math.sqrt(TAU2), K)[:, None] + rng.normal(0, SE, (K, B))
            cov[i] = ndtr(np.quantile(X.ravel(), min(P + m, 1.0), method="inverted_cdf"))
        rows.append(dict(window_days=K, dispersion=round(phi, 2), mean_cost=round(float(D.mean()), 4), noise=round(r / K, 4),
                         radius="Bernstein" if r2 < r1 else "sub-Gaussian", margin=round(m, 4), fail_pct=round(100 * float((cov < P).mean()), 2),
                         median_coverage=round(float(np.median(cov)), 4), margin_needed_by_90pct=round(float(P + m - np.quantile(cov, 0.1)), 4)))
        print(rows[-1])
    with open(os.path.join(out, "revision_general_check.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True); main(out)
