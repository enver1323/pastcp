"""Revision analysis 1: the certificate with known costs, three ways (paper Table 'The certificate with known costs, three ways').

Gaussian scores N(m_j, 1), J = 100 periods of b = 1000, target period 101, alpha = delta = 0.1, 500 pasts per scenario
(the scenarios of the paper's synthetic table). Water-filling weights (mu - c_j)_+ per period, mu the smallest level with
b * sum_j (mu - c_j)_+^2 >= kappa^2(mu), threshold = weighted quantile at level 1 - alpha + mu.

  costs   'ks'  : Kolmogorov distance between N(m_j,1) and N(m_target,1), 2 Phi(|shift|/2) - 1
          'thr' : displacement at the target's 0.9-quantile, |Phi(z_0.9 + shift) - 0.9|
  constant 'two-sided': min(1/2, 4(e-2)(alpha+mu)) log(1/delta)   (two-sided theorem, as in the paper's synthetic table)
           'one-sided': min(1/2, 2(alpha+mu)) log(1/delta)        (Theorem 1 for scores as observations)

Written independently of whatpast_experiments.py.   python revision_threshold_costs.py [output dir]
"""
import json, math, os, sys
import numpy as np
from scipy.special import ndtr, ndtri

ALPHA, DELTA, J, B, NP = 0.1, 0.1, 100, 1000, 500
L = math.log(1 / DELTA); ZP = float(ndtri(1 - ALPHA))
SCENARIOS = ["No drift", "Steady", "Oscillating", "Random walk", "Late break"]
VARIANTS = [("Kolmogorov, two-sided (Thm~\\ref{thm:cert})", "ks", "two-sided"),
            ("Kolmogorov, Thm~\\ref{thm:main}", "ks", "one-sided"),
            ("At the threshold, Thm~\\ref{thm:main}", "thr", "one-sided")]


def kappa2(mu, kind):
    return min(0.5, (4 * (math.e - 2) if kind == "two-sided" else 2) * (ALPHA + mu)) * L


def water_level(cost, kind):
    f = lambda mu: B * np.sum(np.clip(mu - cost, 0, None) ** 2) - kappa2(mu, kind)
    lo, hi = 0.0, ALPHA / 2
    if f(hi) < 0:
        return None                      # no level below alpha/2 is certified: the rule abstains
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if f(mid) >= 0 else (mid, hi)
    return hi


def means(scn, rng):
    j = np.arange(1, J + 2)
    if scn == "No drift": return np.zeros(J + 1)
    if scn == "Steady": return 0.005 * j
    if scn == "Oscillating": return 0.25 * np.sin(2 * np.pi * j / 20)
    if scn == "Random walk": return np.cumsum(rng.normal(0, 0.01, J + 1))
    m = np.zeros(J + 1); m[-1] = 0.3; return m          # late break


def main(out):
    res = {}
    for scn in SCENARIOS:
        rng = np.random.default_rng(20261215)
        acc = {v[0]: {"cov": [], "mu": [], "act": [], "vac": 0} for v in VARIANTS}
        for _ in range(NP):
            m = means(scn, rng); mt = m[-1]; shift = mt - m[:-1]
            X = rng.standard_normal((J, B)) + m[:-1, None]
            cost = {"ks": 2 * ndtr(np.abs(shift) / 2) - 1, "thr": np.abs(ndtr(ZP + shift) - (1 - ALPHA))}
            for name, ck, kind in VARIANTS:
                mu = water_level(cost[ck], kind)
                if mu is None:
                    acc[name]["vac"] += 1; continue
                v = np.clip(mu - cost[ck], 0, None); act = v > 0
                xa = X[act].ravel(); w = np.repeat(v[act], B); o = np.argsort(xa); cw = np.cumsum(w[o]); cw /= cw[-1]
                q = xa[o][min(np.searchsorted(cw, 1 - ALPHA + mu - 1e-12), len(xa) - 1)]
                acc[name]["cov"].append(float(ndtr(q - mt))); acc[name]["mu"].append(mu); acc[name]["act"].append(int(act.sum()))
        res[scn] = {}
        for name, _, _ in VARIANTS:
            c = np.array(acc[name]["cov"])
            if len(c) == 0:
                res[scn][name] = {"vacuous": acc[name]["vac"]}; continue
            res[scn][name] = {"fail": 100 * float((c < 1 - ALPHA).mean()), "fail01": 100 * float((c < 1 - ALPHA - 0.01).mean()),
                              "excess": float(ndtri(np.median(c)) - ZP), "mu": float(np.median(acc[name]["mu"])),
                              "periods": float(np.median(acc[name]["act"])), "vacuous": acc[name]["vac"]}
    json.dump(res, open(os.path.join(out, "revision_threshold_costs.json"), "w"), indent=1)
    rows = []
    for name, _, _ in VARIANTS:
        cells = []
        for scn in SCENARIOS:
            r = res[scn][name]
            cells.append("\\multicolumn{2}{c}{$\\infty$}" if "fail" not in r else f"{r['fail']:.1f}/{r['fail01']:.1f} & {r['excess']:+.3f}")
        rows.append(name + " & " + " & ".join(cells) + " \\\\")
    open(os.path.join(out, "tab_thr_body.tex"), "w").write("\n".join(rows) + "\n")
    for scn in SCENARIOS:
        for name, _, _ in VARIANTS:
            print(f"{scn:12s} | {name:45s} | {res[scn][name]}")
    s = 0.3
    print("late break of 0.3 sd: Kolmogorov distance %.4f, displacement at the 0.9-quantile %.4f" % (2 * ndtr(s / 2) - 1, ndtr(ZP + s) - 0.9))
    print("per unit of a small shift: Kolmogorov %.3f, at the 0.9-quantile %.3f, ratio %.2f" % (
        1 / math.sqrt(2 * math.pi), math.exp(-ZP ** 2 / 2) / math.sqrt(2 * math.pi), math.exp(ZP ** 2 / 2)))


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True); main(out)
