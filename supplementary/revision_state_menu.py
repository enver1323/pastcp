"""Round 5: what to do with the state's effect on the next period. One set of inputs, three choices.

For each series the 180-day burn-in states every input and then carries no weight:
  phi            Run S's plug-in dispersion (for the pooled law);
  phi_s          per state, the same plug-in on the burn-in's days in that state, times 1.25, rounded up, and at least phi:
                 each input is stated for the law it bounds, and Theorem 2 bounds the law given the state;
  pi_s           each state's share of the burn-in's days;
  alpha_s, mu_s  per state, the smallest alpha on {0.20, ..., 0.40} that a state seen in a share pi_s can pay for, and its
                 water level (Theorem 4's count);
  g              the weekly cycle's amplitude: half the range of the burn-in's coverage by place in the week, at the burn-in's
                 0.88-quantile, times 1.25, rounded up to 0.005;
  c0(s)          the target offset per state: how much lower a 28-day window at the pooled level covered on the burn-in's
                 days in state s than on all its days, times 1.25, rounded up to 0.01 (zero if not lower).
Rules on each later day, all at delta = 0.1, Delta = 3e-4 per day, varsigma = 0.05:
  pooled     weights by age alone at level 0.8; claims coverage of the pooled reference law      IGNORE the state's effect
  offset_lo  the pooled threshold; promises 0.8 - c0(s) given the state (Theorem 1(ii))           STATE it
  offset_hi  the pooled certificate at level 0.8 + c0(s); promises 0.8 given the state           STATE it
  state      same-state weights at level 1 - alpha_s (Theorem 2)                                  CERTIFY it
Every rule pays the weekly cycle in its level: e_cyc = g * sum_p |W_p / W - 1/7|, the stated amplitude times the realised
imbalance of its weights over the seven places in the week. This bounds the cycle term deterministically (for a profile psi
with mean zero and range at most 2g, |sum_p (W_p/W - 1/7) psi_p| <= g sum_p |W_p/W - 1/7|), so the proof is unchanged;
Lemma 5 is the statement that weights by age alone make the imbalance small.
The state: a day is bad if more than 20% of the previous day's scores exceeded the 0.88-quantile of the 28 days before.

Usage: python revision_state_menu.py SUPPLEMENT_CODE DATA_FILE OUT [first last] [--columns-from DIR]
       DATA_FILE is the hourly matrix (electricity.txt.gz, or another file of the same layout).
"""
import glob
import math
import os
import sys

import numpy as np
import pandas as pd

DELTA_CONF, DELTA, SIG, BURN, B, PLACES = 0.1, 3e-4, 0.05, 180, 24, 7
ALPHAS = (0.20, 0.25, 0.30, 0.35, 0.40)
NMAX = int(math.ceil(0.5 * max(ALPHAS) / DELTA)) + 1
L1, L2 = math.log(1 / DELTA_CONF), math.log(2 / DELTA_CONF)
W = C4 = None


def load_helpers(code):
    global W, C4
    sys.path.insert(0, os.path.abspath(code))
    import whatpast_experiments as _W
    import confirmation4 as _C4
    W, C4 = _W, _C4


def kappa2(mu, alpha, phi, logd, sig=SIG, b=B):
    """Score units (V = b sum v^2), budget on average; the allowance in the variance bounded by sig mu sqrt(b) / kappa."""
    k2 = 2.0 * (phi * (alpha + mu) + mu * b / 3.0) * logd
    for _ in range(50):
        k2 = 2.0 * (phi * (alpha + mu + sig * mu * math.sqrt(b / k2)) + mu * b / 3.0) * logd
    return k2


def water_level(alpha, phi, pi, logd, extra=0.0):
    """Smallest water level at which a state seen in a share pi of days meets V >= kappa^2 in expectation, if then
    mu + e + extra < alpha / 2; else nan."""
    k = np.arange(1, NMAX + 1)
    for mu in np.arange(0.005, alpha / 2, 0.0005):
        v = np.clip(mu - k * DELTA, 0, None)
        if B * pi * float((v ** 2).sum()) >= kappa2(mu, alpha, phi, logd):
            e = SIG * math.sqrt(float((v ** 2).sum())) / (math.sqrt(pi) * float(v.sum()))
            return float(mu) if mu + e + extra < alpha / 2 else np.nan
    return np.nan


def stated_level(pi, phi, extra=0.0):
    for alpha in ALPHAS:
        mu = water_level(alpha, phi, pi, L2, extra)
        if mu == mu:
            return alpha, mu
    return np.nan, np.nan


def bad_states(S, q=0.88):
    bad = np.zeros(len(S), bool)
    for i in range(29, len(S)):
        u = np.quantile(np.concatenate(S[i - 29:i - 1]), q)
        bad[i] = np.mean(S[i - 1] > u) > 0.2
    return bad


def cycle_amplitude(S, end=BURN):
    u = np.quantile(np.concatenate(S[:end]), 0.88)
    cov = np.array([np.mean(s <= u) for s in S[:end]])
    p = np.arange(end) % PLACES
    psi = np.array([cov[p == j].mean() for j in range(PLACES)]) - cov.mean()
    return math.ceil(1.25 * (psi.max() - psi.min()) / 2 / 0.005 - 1e-9) * 0.005


def imbalance(v, places):
    w = np.bincount(places, weights=v, minlength=PLACES)
    return float(np.abs(w / w.sum() - 1 / PLACES).sum())


def offsets(S, bad, level):
    cov = np.array([np.mean(S[i] <= np.quantile(np.concatenate(S[i - 28:i]), level)) for i in range(57, BURN)])
    st = bad[57:BURN]
    out = {}
    for s in (False, True):
        if (st == s).sum() < 5:
            out[s] = np.nan
            continue
        d = cov.mean() - cov[st == s].mean()
        out[s] = 0.0 if d <= 0 else math.ceil(125 * d - 1e-9) / 100
    return out


def certify(S, i, v, ages, alpha, mu, phi, logd, g):
    """Theorem 1 / 2's check on realised weights; returns (level, threshold, e, e_cyc) or None."""
    keep = v > 0
    if not keep.any():
        return None
    V = B * float((v ** 2).sum())
    e = SIG * math.sqrt(float((v ** 2).sum())) / float(v.sum())
    ec = g * imbalance(v[keep], (i - ages[keep]) % PLACES)
    if V >= kappa2(mu, alpha, phi, logd) and mu + e + ec < alpha / 2:
        level = 1 - alpha + mu + e + ec
        q = W.wquantile(np.concatenate([S[i - a] for a in ages[keep]]), np.repeat(v[keep], B), level)
        return level, q, e, ec
    return None


def series_inputs(S):
    J = len(S)
    means = np.array([s.mean() for s in S])
    lab = np.array([W._level_label(means, i) for i in range(J)])
    phi, _ = C4.stated(S, lab, 0.2)
    bad = bad_states(S)
    g = cycle_amplitude(S)
    pis = {s: max(float(np.mean(bad[29:BURN] == s)), 1e-3) for s in (False, True)}
    burn_places = np.arange(29, BURN) % PLACES
    imb = {s: imbalance(np.ones(int((bad[29:BURN] == s).sum())), burn_places[bad[29:BURN] == s]) if (bad[29:BURN] == s).sum() else 1.0
           for s in (False, True)}
    phis = {}
    for s in (False, True):
        days = [S[i] for i in range(29, BURN) if bad[i] == s]
        plug = W.dispersion(days, recent=None) if len(days) >= 10 else np.inf
        phis[s] = max(phi, math.ceil(12.5 * plug - 1e-9) / 10) if np.isfinite(plug) else np.nan
    stated = {s: (stated_level(pis[s], phis[s], extra=g * imb[s]) if phis[s] == phis[s] else (np.nan, np.nan)) for s in (False, True)}
    mu_p = water_level(0.2, phi, 1.0, L1)
    c0 = offsets(S, bad, 0.8 + (mu_p if mu_p == mu_p else 0.064))
    mu_hi = {s: (water_level(0.2 - c0[s], phi, 1.0, L1) if c0[s] == c0[s] and 0.2 - c0[s] >= 0.05 else np.nan) for s in (False, True)}
    return dict(phi=phi, phis=phis, bad=bad, g=g, pis=pis, stated=stated, mu_p=mu_p, c0=c0, mu_hi=mu_hi)


def run_series(S, col):
    J = len(S)
    inp = series_inputs(S)
    bad, g, phi = inp["bad"], inp["g"], inp["phi"]
    u_all = np.quantile(np.concatenate(S), 0.88)                       # audit only: the cycle profile of the whole series
    cov_day = np.array([np.mean(s <= u_all) for s in S])
    psi = np.array([cov_day[np.arange(J) % PLACES == p].mean() for p in range(PLACES)]) - cov_day.mean()
    rows = []
    for i in range(BURN, J):
        s = bool(bad[i])
        ages = np.arange(1, min(i - BURN, NMAX) + 1)
        r = dict(column=col, day=i, bad=s)
        # pooled: ignore the state
        mu = inp["mu_p"]
        if mu == mu:
            v = np.clip(mu - ages * DELTA, 0, None)
            out = certify(S, i, v, ages, 0.2, mu, phi, L1, g)
            if out:
                r.update(pooled_cert=True, pooled_level=out[0], pooled_cov=float(np.mean(S[i] <= out[1])), pooled_ec=out[3])
                c0 = inp["c0"][s]
                if c0 == c0:
                    r.update(offset_lo_cert=True, offset_lo_promise=0.8 - c0, offset_lo_cov=r["pooled_cov"])
        # offset_hi: the pooled certificate at level 0.8 + c0(s), promise 0.8
        c0, mu = inp["c0"][s], inp["mu_hi"][s]
        if c0 == c0 and mu == mu:
            v = np.clip(mu - ages * DELTA, 0, None)
            out = certify(S, i, v, ages, 0.2 - c0, mu, phi, L1, g)
            if out:
                r.update(offset_hi_cert=True, offset_hi_level=out[0], offset_hi_cov=float(np.mean(S[i] <= out[1])))
        # state: certify the state's effect (Theorem 2)
        alpha, mu = inp["stated"][s]
        r.update(alpha_s=alpha, mu_s=mu)
        if alpha == alpha:
            v_age = np.clip(mu - ages * DELTA, 0, None)
            v = v_age * (bad[i - ages] == s)
            out = certify(S, i, v, ages, alpha, mu, inp["phis"][s], L2, g)
            if out:
                places = (i - ages) % PLACES
                r.update(state_cert=True, state_level=out[0], state_promise=1 - alpha, state_cov=float(np.mean(S[i] <= out[1])),
                         state_e=out[2], state_ec=out[3],
                         cycle_state=float((v * psi[places]).sum() / v.sum()), cycle_age=float((v_age * psi[places]).sum() / v_age.sum()))
        rows.append(r)
    d = pd.DataFrame(rows)
    for k in ("pooled_cert", "offset_lo_cert", "offset_hi_cert", "state_cert"):
        d[k] = d.get(k, pd.Series(False, index=d.index)).fillna(False).astype(bool)
    d["phi"], d["g"] = phi, g
    d["phi_good"], d["phi_bad"] = inp["phis"][False], inp["phis"][True]
    d["c0_good"], d["c0_bad"] = inp["c0"][False], inp["c0"][True]
    d["pi_bad"] = inp["pis"][True]
    return d


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    CODE, DATA, OUT = args[:3]
    load_helpers(CODE)
    os.makedirs(OUT, exist_ok=True)
    A = pd.read_csv(DATA, header=None).to_numpy(float)
    total = A.sum(1)
    if "--columns-from" in sys.argv:
        src = sys.argv[sys.argv.index("--columns-from") + 1]
        cols = sorted(int(os.path.basename(f)[9:12]) for f in glob.glob(os.path.join(src, "daily_col*.csv.gz")))
    else:
        cols = [c for c in range(A.shape[1]) if C4.in_service(A, c)]
    if len(args) > 4:
        cols = cols[int(args[3]):int(args[4])]
    for c in cols:
        run_series(C4.scores(A, total, c), c).round(6).to_csv(os.path.join(OUT, f"menu_col{c:03d}.csv.gz"), index=False)
    print("done", len(cols), flush=True)
