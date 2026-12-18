"""Theorem 2 where the truth is known (computed for the revision).

Periods of b = 24 scores. An observable state s_t (0 good, 1 bad) follows a Markov chain with P(1 -> 1) = 0.6 and
P(0 -> 1) = 0.1 (a fifth of periods are bad), known when the period starts. Scores of period t: |Z| sigma_s exp(gamma t)
exp(eta_t), with sigma = (1, 1.6), drift gamma = 4e-4 per period (at most 1.8e-4 per period at the threshold, inside the
stated 3e-4), and a shock eta_t ~ N(0, 0.15^2) shared by the period's scores. The state is observed and the shocks are
independent, so coverage given the past equals coverage given the state, F^(s)_{J+1}(q), which is computed exactly.

Rules, at delta = 0.1: Theorem 2 with a level per state stated from the stationary shares (alphas 0.20 ... 0.40), same-
state weights; and the pooled rule (age-only water-filling at level 0.8, Run S's form without a label), read separately
for targets in each state. For each simulated past both target states are evaluated (the theorem bounds each state's
failure separately). Prints and writes revision_state_sim.csv.

Usage: python revision_state_sim.py OUT [n_pasts]
"""
import math
import os
import sys

import numpy as np
import pandas as pd
from numpy.polynomial.hermite_e import hermegauss
from scipy.stats import norm

OUT = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
B, J, DELTA, DELTA_CONF, K_STATES = 24, 400, 3e-4, 0.1, 2
SIGMA, GAMMA, TAU = (1.0, 1.6), 4e-4, 0.15
P_STAY_BAD, P_TO_BAD = 0.6, 0.1
PI = {0: 1 - P_TO_BAD / (P_TO_BAD + 1 - P_STAY_BAD), 1: P_TO_BAD / (P_TO_BAD + 1 - P_STAY_BAD)}
ALPHAS = (0.20, 0.25, 0.30, 0.35, 0.40)
NMAX = int(math.ceil(0.5 * max(ALPHAS) / DELTA)) + 1
X, WH = hermegauss(40)
WH = WH / WH.sum()


WORLDS = {"as stated": dict(tau=TAU, gamma=GAMMA), "inputs broken": dict(tau=2 * TAU, gamma=5 * GAMMA)}


def law(u, s, t, tau=TAU, gamma=GAMMA):
    """F^(s)_t(u): the law of a score of period t in state s, the shock integrated out."""
    scale = SIGMA[s] * math.exp(gamma * t) * np.exp(tau * X)
    return float((WH * (2 * norm.cdf(np.asarray(u)[..., None] / scale) - 1)).sum(-1))


def quantile(p, s, t):
    lo, hi = 0.0, 20.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if law(mid, s, t, TAU, 0.0) < p else (lo, mid)
    return hi


def dispersion():
    """b Var(X(u)) / (q (1 - q)) at the 0.8-quantile of each state's law; the larger, rounded up to 0.1."""
    out = []
    for s in (0, 1):
        u = quantile(0.8, s, 0)
        scale = SIGMA[s] * np.exp(TAU * X)
        q_eta = 1 - (2 * norm.cdf(u / scale) - 1)
        q = (WH * q_eta).sum()
        var = (WH * q_eta * (1 - q_eta)).sum() / B + (WH * (q_eta - q) ** 2).sum()
        out.append(B * var / (q * (1 - q)))
    return math.ceil(10 * max(out)) / 10


def kappa2(mu, alpha, phi, logd):
    return 2.0 * (phi * (alpha + mu) + mu * B / 3.0) * logd


def stated_level(pi, phi, logd, alphas=ALPHAS):
    k = np.arange(1, NMAX + 1)
    for alpha in alphas:
        for mu in np.arange(0.005, alpha / 2, 0.0005):
            v = np.clip(mu - k * DELTA, 0, None)
            if B * pi * float((v ** 2).sum()) >= kappa2(mu, alpha, phi, logd):
                if mu < alpha / 2:
                    return alpha, float(mu)
                break
    return np.nan, np.nan


def wquantile(x, w, level):
    o = np.argsort(x)
    cw = np.cumsum(w[o])
    return x[o][np.searchsorted(cw, level * cw[-1])]


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    phi = dispersion()
    L2 = math.log(K_STATES / DELTA_CONF)
    stated = {s: stated_level(PI[s], phi, L2) for s in (0, 1)}
    pooled_alpha, pooled_mu = stated_level(1.0, phi, math.log(1 / DELTA_CONF), alphas=(0.20,))
    print(f"phi stated {phi}; stated levels by state {stated}; pooled water level {pooled_mu}")
    ages = np.arange(1, NMAX + 1)
    rows = []
    for world, wp in WORLDS.items():
      rng = np.random.default_rng(20261215)
      for n in range(N):
          s = np.zeros(J + 2, int)
          s[0] = rng.random() < PI[1]
          for t in range(1, J + 2):
              s[t] = rng.random() < (P_STAY_BAD if s[t - 1] else P_TO_BAD)
          t_idx = np.arange(1, J + 1)
          scale = np.array(SIGMA)[s[1:J + 1]] * np.exp(wp['gamma'] * t_idx) * np.exp(wp['tau'] * rng.standard_normal(J))
          S = np.abs(rng.standard_normal((J, B))) * scale[:, None]          # row j = period j + 1; the last row is period J
          past_state = s[J + 1 - ages]                                      # state of the period k back
          rows_k = J - ages                                                 # its row in S
          # pooled rule
          v = np.clip(pooled_mu - ages * DELTA, 0, None)
          keep = v > 0
          q_pool = wquantile(S[rows_k[keep]].ravel(), np.repeat(v[keep], B), 0.8 + pooled_mu)
          for target in (0, 1):
              alpha, mu = stated[target]
              rec = dict(world=world, past=n, state=target, pooled_cov=law(q_pool, target, J + 1, **wp))
              rec["pooled_fail"] = rec["pooled_cov"] < 0.8
              if alpha == alpha:
                  v = np.clip(mu - ages * DELTA, 0, None) * (past_state == target)
                  cert = B * float((v ** 2).sum()) >= kappa2(mu, alpha, phi, L2)
                  rec.update(alpha=alpha, cert=cert)
                  if cert:
                      keep = v > 0
                      q = wquantile(S[rows_k[keep]].ravel(), np.repeat(v[keep], B), 1 - alpha + mu)
                      rec["cov"] = law(q, target, J + 1, **wp)
                      rec["fail"] = rec["cov"] < 1 - alpha
              rows.append(rec)
    d = pd.DataFrame(rows)
    d.to_csv(os.path.join(OUT, "revision_state_sim.csv"), index=False)
    for (world, st), g in d.groupby(["world", "state"], sort=False):
        c = g[g["cert"] == True]  # noqa: E712
        m = c["cov"] - (1 - g["alpha"].iloc[0])
        print(f"[{world}] 5th percentile of coverage minus level on certified pasts {m.quantile(0.05):.3f}; ", end="")
        print(f"state {'bad' if st else 'good'}: stated level {1 - g['alpha'].iloc[0]:.2f}; certified in {g['cert'].mean()*100:.1f}% of pasts; "
              f"fails in {(g['fail'] == True).mean()*100:.2f}% of pasts (bound: {100*DELTA_CONF/K_STATES:.0f}% per state); "
              f"mean coverage on certified pasts {c['cov'].mean():.3f}; pooled rule at 0.8: fails in {g['pooled_fail'].mean()*100:.1f}% of pasts, "
              f"mean coverage {g['pooled_cov'].mean():.3f}")
