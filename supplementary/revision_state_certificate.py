"""The certificate given a state (Theorem 2 of the revised paper), on Run S's client series. Computed after the runs.

Run S's certificate conditions on a label about the previous day's *mean* score. A user asks for coverage given what
the previous day showed in the *tail*. This script runs the state-conditional certificate: the period k back gets
weight (mu_s - k Delta)_+ only if it was in the same state as the target; mu_s is fixed per series and state from the
burn-in; a day is certified only if the realised weights meet V_s(mu_s) >= kappa^2(mu_s) and mu_s + e < alpha/2.

State of a period: the previous period was *bad*, i.e. more than 20% of its scores lay above the 0.88-quantile of the
28 periods before it (known when the period starts; no rule involved).

Everything else is Run S's: forecaster, burn-in of 180 days, phi stated from the burn-in, Delta = 3e-4 per period,
sig = 0.05, alpha = 0.2; delta = 0.1 split over the two states (L = log(2/delta)).

Also: (Q1) the constant target cost c0 each series' burn-in would state, and how many series stay certified with it;
(audit) coverage given the past by state for Run S and the state-conditional certificate, pooled, within 30-day blocks
of a series, and by days since the last day below 0.8.

Usage: python revision_state_certificate.py SUPPLEMENT_CODE ELECTRICITY_FILE OUT [first last]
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

ALPHA, DELTA_CONF, DELTA, SIG, BURN, B = 0.2, 0.1, 3e-4, 0.05, 180, 24
K_STATES = 2
L = math.log(K_STATES / DELTA_CONF)
NMAX = int(math.ceil(0.5 * ALPHA / DELTA)) + 1          # periods that can carry weight (mu < alpha/2)


def bad_states(S, q=0.88):
    bad = np.zeros(len(S), bool)
    for i in range(29, len(S)):
        u = np.quantile(np.concatenate(S[i - 29:i - 1]), q)
        bad[i] = np.mean(S[i - 1] > u) > 0.2
    return bad


def kappa2(mu, eprime, phi):
    """Corollary 1(b)'s constant in score units (V = b sum v^2), budget on average (qbar = 1), allowance e' in the variance."""
    return 2.0 * (phi * (ALPHA + mu + eprime) + mu * B / 3.0) * L


def mu_from_burnin(pi, phi):
    """Smallest water level (step 5e-4) at which a state seen in a share pi of periods would meet V >= kappa^2."""
    k = np.arange(1, NMAX + 1)
    for mu in np.arange(0.005, ALPHA / 2, 0.0005):
        v = np.clip(mu - k * DELTA, 0, None)
        vs = v * math.sqrt(pi)                                   # expected weights of the state's periods
        ep = SIG * math.sqrt(float((v ** 4).sum() * pi)) / float((v ** 2).sum() * pi)
        if B * float((vs ** 2).sum()) >= kappa2(mu, ep, phi):
            return float(mu)
    return np.inf


def target_cost(S, bad):
    cov, flag = [], []
    for i in range(29, BURN):
        u = np.quantile(np.concatenate(S[i - 28:i]), 0.85)
        cov.append(np.mean(S[i] <= u))
        flag.append(bad[i])
    cov, flag = np.array(cov), np.array(flag)
    if flag.sum() < 10:
        return 0.0
    return math.ceil(125 * max(0.0, cov.mean() - cov[flag].mean()) - 1e-9) / 100


def run_column(A, total, col):
    S = C4.scores(A, total, col)
    J = len(S)
    means = np.array([s.mean() for s in S])
    lab = np.array([W._level_label(means, i) for i in range(J)])
    phi, gap = C4.stated(S, lab, ALPHA)
    bad = bad_states(S)
    burn_states = bad[29:BURN]
    mu = {s: mu_from_burnin(max(float(np.mean(burn_states == s)), 1e-3), phi) for s in (False, True)}
    c0 = target_cost(S, bad)
    rows = []
    for i in range(BURN, J):
        s = bool(bad[i])
        r = dict(column=col, day=i, bad=s, mu_state=mu[s], c0=c0, phi=phi)
        m = mu[s]
        cert = False
        if np.isfinite(m):
            n = min(i, NMAX)
            ages = np.arange(1, n + 1)
            v = np.clip(m - ages * DELTA, 0, None) * (bad[i - ages] == s)
            if v.sum() > 0:
                ep = SIG * math.sqrt(float((v ** 4).sum())) / float((v ** 2).sum())
                e = SIG * math.sqrt(float((v ** 2).sum())) / float(v.sum())
                if B * float((v ** 2).sum()) >= kappa2(m, ep, phi) and m + e < ALPHA / 2:
                    keep = v > 0
                    pool = np.concatenate([S[i - a] for a in ages[keep]])
                    q = W.wquantile(pool, np.repeat(v[keep], B), 1 - ALPHA + m + e)
                    cert = True
                    r.update(level_state=1 - ALPHA + m + e, cov_state=float(np.mean(S[i] <= q)))
        r["cert_state"] = cert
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
        run_column(A, total, c).round(6).to_csv(os.path.join(OUT, f"state_col{c:03d}.csv.gz"), index=False)
    print("done", len(cols), flush=True)
