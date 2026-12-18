"""The certificate given a state with a level per state (Theorem 2 of the revised paper), on Run S's client series.
Computed after the runs; post hoc on series already scored.

Rule, exactly as Theorem 2 states it:
  - The burn-in (first 180 scored days) states every input and then carries no weight: phi (Run S's plug-in), the
    share pi_s of days in each state, and for each state a level 1 - alpha_s and a water level mu_s. alpha_s is the
    smallest value in ALPHAS whose water level, at the burn-in's share pi_s, leaves mu_s + e below alpha_s / 2.
  - Day i in state s: the day k back gets weight (mu_s - k Delta)_+ if it is in state s and after the burn-in. The day
    is certified at level 1 - alpha_s + mu_s + e if V = b sum v^2 >= kappa^2(mu_s) and mu_s + e < alpha_s / 2.
  - kappa^2 uses a deterministic bound on the variance allowance, e' <= sig mu / ||v||_2 <= sig mu sqrt(b) / kappa.
State: the previous day is bad if more than 20% of its scores exceeded the 0.88-quantile of the 28 days before it.
Also recorded: the weekly-cycle term under the state weights and under age-only weights (an audit of Lemma 5's use).

Usage: python revision_state_levels.py SUPPLEMENT_CODE ELECTRICITY_FILE OUT [first last]
"""
import glob
import math
import os
import sys

import numpy as np
import pandas as pd

CODE, ECL, OUT = sys.argv[1:4]
sys.path.insert(0, os.path.abspath(CODE))
import whatpast_experiments as W  # noqa: E402
import confirmation4 as C4  # noqa: E402

DELTA_CONF, DELTA, SIG, BURN, B, K_STATES = 0.1, 3e-4, 0.05, 180, 24, 2
ALPHAS = (0.20, 0.25, 0.30, 0.35, 0.40)
L = math.log(K_STATES / DELTA_CONF)
NMAX = int(math.ceil(0.5 * max(ALPHAS) / DELTA)) + 1


def kappa2(mu, alpha, phi, sig=SIG, b=B, logd=L):
    """Score units (V = b sum v^2); budget on average (qbar = 1); e' bounded by sig mu sqrt(b) / kappa (fixed point)."""
    k2 = 2.0 * (phi * (alpha + mu) + mu * b / 3.0) * logd
    for _ in range(50):
        k2 = 2.0 * (phi * (alpha + mu + sig * mu * math.sqrt(b / k2)) + mu * b / 3.0) * logd
    return k2


def stated_level(pi, phi, sig=SIG, b=B, delta=DELTA, alphas=ALPHAS):
    """Smallest alpha in alphas (and its water level) that a state seen in a share pi of days can pay for."""
    k = np.arange(1, NMAX + 1)
    for alpha in alphas:
        for mu in np.arange(0.005, alpha / 2, 0.0005):
            v = np.clip(mu - k * delta, 0, None)
            if b * pi * float((v ** 2).sum()) >= kappa2(mu, alpha, phi, sig, b):
                e = sig * math.sqrt(float((v ** 2).sum())) / (math.sqrt(pi) * float(v.sum()))
                if mu + e < alpha / 2:
                    return alpha, float(mu)
                break
    return np.nan, np.nan


def bad_states(S, q=0.88):
    bad = np.zeros(len(S), bool)
    for i in range(29, len(S)):
        u = np.quantile(np.concatenate(S[i - 29:i - 1]), q)
        bad[i] = np.mean(S[i - 1] > u) > 0.2
    return bad


def run_column(A, total, col):
    S = C4.scores(A, total, col)
    J = len(S)
    means = np.array([s.mean() for s in S])
    lab = np.array([W._level_label(means, i) for i in range(J)])
    phi, _ = C4.stated(S, lab, 0.2)
    bad = bad_states(S)
    pis = {s: max(float(np.mean(bad[29:BURN] == s)), 1e-3) for s in (False, True)}
    stated = {s: stated_level(pis[s], phi) for s in (False, True)}
    # weekly cycle at the series' pooled 0.88-quantile: coverage of each place in the week minus the mean (audit only)
    u = np.quantile(np.concatenate(S), 0.88)
    cov_day = np.array([np.mean(s <= u) for s in S])
    psi = np.array([cov_day[np.arange(J) % 7 == p].mean() for p in range(7)]) - cov_day.mean()
    rows = []
    for i in range(BURN, J):
        s = bool(bad[i])
        alpha, mu = stated[s]
        r = dict(column=col, day=i, bad=s, alpha_s=alpha, mu_s=mu, phi=phi, cert=False)
        if alpha == alpha:
            ages = np.arange(1, min(i - BURN, NMAX) + 1)
            if len(ages):
                v_age = np.clip(mu - ages * DELTA, 0, None)
                v = v_age * (bad[i - ages] == s)
                if v.sum() > 0:
                    e = SIG * math.sqrt(float((v ** 2).sum())) / float(v.sum())
                    if B * float((v ** 2).sum()) >= kappa2(mu, alpha, phi) and mu + e < alpha / 2:
                        keep = v > 0
                        pool = np.concatenate([S[i - a] for a in ages[keep]])
                        level = 1 - alpha + mu + e
                        q = W.wquantile(pool, np.repeat(v[keep], B), level)
                        places = (i - ages) % 7
                        r.update(cert=True, level=level, cov=float(np.mean(S[i] <= q)),
                                 cycle_state=float((v * psi[places]).sum() / v.sum()),
                                 cycle_age=float((v_age * psi[places]).sum() / v_age.sum()))
        rows.append(r)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    A = pd.read_csv(ECL, header=None).to_numpy(float)
    total = A.sum(1)
    cols = sorted(int(os.path.basename(f)[9:12]) for f in glob.glob(os.path.join(CODE, "results", "confirm4", "daily_col*.csv.gz")))
    if len(sys.argv) > 5:
        cols = cols[int(sys.argv[4]):int(sys.argv[5])]
    for c in cols:
        run_column(A, total, c).round(6).to_csv(os.path.join(OUT, f"levels_col{c:03d}.csv.gz"), index=False)
    print("done", len(cols), flush=True)
