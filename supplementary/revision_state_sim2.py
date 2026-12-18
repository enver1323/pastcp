"""Theorem 2 where the truth is known and the state is computed from the scores (round 5).

Periods of b = 24 scores, x_{t,i} = |Z_{t,i}| exp(gamma t + eta_t), with eta_t = rho eta_{t-1} + sqrt(1 - rho^2) tau eps_t:
shocks that persist (rho = 0.7, tau = 0.25; Z and eps standard normal). The state is computed from the scores as on the data:
a period is bad if more than 20% of the previous period's scores exceeded the 0.88-quantile of the 28 periods before. With
these values about a fifth of periods are bad and a 28-period window covers about 0.07 less after a bad one, as on the
electricity series. The state carries information about the next period (through eta) but not all of it: the past knows
eta better than the state does, so coverage given the state and coverage given the past differ (D0 is not zero).
Truth for the target period J + 1 = 401:
  given the past   G_J(u) = E[F(u | eta_{J+1}) | every past score], by a grid filter for eta (201 points);
  given the state  F^(s)(u) = E[F(u | eta_{J+1}) | s_{J+1} = s], from 200,000 auxiliary windows of 30 periods;
  where F(u | eta) = 2 Phi(u exp(-gamma (J+1) - eta)) - 1.
Rules exactly as on the data (revision_state_menu.py): every input stated from the first 180 periods, which then carry no
weight (phi by Run S's plug-in, phi_s per state, each state's share, a level per state, the cycle amplitude, the offsets); Delta = 3e-4; varsigma = 0.05;
delta = 0.1. pooled: weights by age at level 0.8 (ignores the state); state: Theorem 2.
Also the two rules that state the state's effect instead (Theorem 1(ii)): the offset c0(s) stated from the burn-in, either
lowering the pooled promise to 0.8 - c0(s) (offset_lo) or raising the pooled level by c0(s) and promising 0.8 (offset_hi).
Worlds: "m<x>": the drift gamma is x times the rate that moves coverage at the 0.8-quantile by the stated Delta per period,
x in {0.5, 1, 2, 4}, persistence 0.7 throughout; "grow": drift as stated, persistence 0.3 during the burn-in and 0.85 after,
so the state's effect on the next period grows after the inputs were stated (the marginal law of eta is unchanged).
Writes sim2_<world>.csv (one row per past) and prints a summary.
Usage: python revision_state_sim2.py SUPPLEMENT_CODE SUPP_ADDITIONS OUT N_PASTS WORLD [seed]   (WORLD: m0.5, m1, m2, m4, grow)
"""
import functools
import math
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

CODE, SA, OUT = sys.argv[1:4]
N, WORLD = int(sys.argv[4]), sys.argv[5]
M = 1.0 if WORLD == "grow" else float(WORLD[1:])
SEED = int(sys.argv[6]) if len(sys.argv) > 6 else 20261215
sys.path.insert(0, os.path.abspath(SA))
import revision_state_menu as R  # noqa: E402

R.load_helpers(CODE)
B, J, TAU = 24, 400, 0.25
RHO_BURN, RHO = (0.3, 0.85) if WORLD == "grow" else (0.7, 0.7)
GAMMA = M * R.DELTA / (2 * norm.pdf(norm.ppf(0.9)) * norm.ppf(0.9))       # coverage at the 0.8-quantile moves by M * Delta
T_TARGET = J + 1
GRID = np.linspace(-5 * TAU, 5 * TAU, 201)
def transition(rho):
    t = norm.pdf(GRID[None, :], rho * GRID[:, None], math.sqrt(1 - rho ** 2) * TAU)
    return t / t.sum(1, keepdims=True)


TRANS, TRANS_BURN = transition(RHO), transition(RHO_BURN)


def rho_at(t):
    return RHO_BURN if t <= 180 else RHO


@functools.lru_cache(maxsize=None)
def stated_level_cached(pi, phi, extra):
    return R.stated_level(pi, phi, extra)


@functools.lru_cache(maxsize=None)
def pooled_mu_cached(phi):
    return R.water_level(0.2, phi, 1.0, R.L1)


@functools.lru_cache(maxsize=None)
def pooled_mu_cached_alpha(alpha, phi):
    return R.water_level(alpha, phi, 1.0, R.L1)


def F_given_eta(u, eta, t=T_TARGET):
    return 2 * norm.cdf(np.asarray(u)[..., None] * np.exp(-GAMMA * t - eta)) - 1


def aux_state_samples(rng, n=200_000, chunk=10_000):
    """eta_{J+1} for windows whose period J+1 is in each state (the state uses periods J-28..J)."""
    out = {False: [], True: []}
    for _ in range(n // chunk):
        eta = np.empty((chunk, 30))
        eta[:, 0] = rng.normal(0, TAU, chunk)
        for t in range(1, 30):
            eta[:, t] = RHO * eta[:, t - 1] + math.sqrt(1 - RHO ** 2) * TAU * rng.normal(size=chunk)
        times = np.arange(T_TARGET - 29, T_TARGET)                  # periods J-28 .. J, then J+1
        x = np.abs(rng.normal(size=(chunk, 29, B))) * np.exp(GAMMA * times[None, :, None] + eta[:, :29, None])
        u = np.quantile(x[:, :28, :].reshape(chunk, -1), 0.88, axis=1)
        bad = (x[:, 28, :] > u[:, None]).mean(1) > 0.2
        for s in (False, True):
            out[s].append(eta[bad == s, 29])
    return {s: np.concatenate(v) for s, v in out.items()}


def F_state(u, eta_s):
    return F_given_eta(u, eta_s).mean(-1)


def quantile_state(p, eta_s):
    lo, hi = 0.0, 50.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if F_state(mid, eta_s) < p else (lo, mid)
    return hi


def filter_predict(S):
    """Predictive distribution of eta_{J+1} on GRID given every past score."""
    post = norm.pdf(GRID, 0, TAU)
    post /= post.sum()
    for t, x in enumerate(S, start=1):
        if t > 1:
            post = post @ (TRANS_BURN if t <= 180 else TRANS)
        ll = -B * (GAMMA * t + GRID) - 0.5 * float((x ** 2).sum()) * np.exp(-2 * (GAMMA * t + GRID))
        post = post * np.exp(ll - ll.max())
        post /= post.sum()
    return post @ TRANS


def one_past(rng):
    eta = np.empty(J + 1)
    eta[0] = rng.normal(0, TAU)
    for t in range(1, J + 1):                                          # eta[t] is the shock of period t + 1
        r = rho_at(t + 1)
        eta[t] = r * eta[t - 1] + math.sqrt(1 - r ** 2) * TAU * rng.normal()
    times = np.arange(1, J + 1)
    S = [np.abs(rng.normal(size=B)) * math.exp(GAMMA * t + e) for t, e in zip(times, eta[:J])]
    # inputs from the burn-in, exactly as on the data
    means = np.array([s.mean() for s in S[:R.BURN]])
    lab = np.array([R.W._level_label(means, i) for i in range(R.BURN)])
    phi, _ = R.C4.stated(S, np.concatenate([lab, np.zeros(J - R.BURN, int)]), 0.2)
    bad = R.bad_states(S)
    u_t = np.quantile(np.concatenate(S[J - 29:J - 1]), 0.88)
    s = bool(np.mean(S[J - 1] > u_t) > 0.2)                             # the target's state
    g = R.cycle_amplitude(S)
    burn = bad[29:R.BURN]
    pi = max(float(np.mean(burn == s)), 1e-3)
    places = np.arange(29, R.BURN) % R.PLACES
    imb = R.imbalance(np.ones(int((burn == s).sum())), places[burn == s]) if (burn == s).sum() else 1.0
    days = [S[i] for i in range(29, R.BURN) if bad[i] == s]
    plug = R.W.dispersion(days, recent=None) if len(days) >= 10 else np.inf
    phi_s = max(phi, math.ceil(12.5 * plug - 1e-9) / 10) if np.isfinite(plug) else np.nan
    alpha, mu = stated_level_cached(round(pi, 3), phi_s, round(g * imb, 4)) if phi_s == phi_s else (np.nan, np.nan)
    ages = np.arange(1, min(J - R.BURN, R.NMAX) + 1)
    rec = dict(state=s, phi=phi, g=g, alpha=alpha)
    mu_p = pooled_mu_cached(phi)
    if mu_p == mu_p:
        out = R.certify(S, J, np.clip(mu_p - ages * R.DELTA, 0, None), ages, 0.2, mu_p, phi, R.L1, g)
        if out:
            rec.update(pooled_cert=True, pooled_q=out[1])
    c0 = R.offsets(S, bad, 0.8 + (mu_p if mu_p == mu_p else 0.064))[s]
    rec["c0"] = c0
    if c0 == c0 and rec.get("pooled_cert"):
        rec.update(offset_lo_cert=True, offset_lo_promise=0.8 - c0)
    mu_hi = pooled_mu_cached_alpha(round(0.2 - c0, 2), phi) if c0 == c0 and 0.2 - c0 >= 0.05 else np.nan
    if mu_hi == mu_hi:
        out = R.certify(S, J, np.clip(mu_hi - ages * R.DELTA, 0, None), ages, 0.2 - c0, mu_hi, phi, R.L1, g)
        if out:
            rec.update(offset_hi_cert=True, offset_hi_q=out[1])
    if alpha == alpha:
        v = np.clip(mu - ages * R.DELTA, 0, None) * (bad[J - ages] == s)
        out = R.certify(S, J, v, ages, alpha, mu, phi_s, R.L2, g)
        if out:
            rec.update(state_cert=True, state_q=out[1])
    rec["pred"] = filter_predict(S)
    return rec


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(SEED)
    eta_s = aux_state_samples(np.random.default_rng(SEED + 1))
    eta_sub = {s: v[:20_000] for s, v in eta_s.items()}
    u_s = {(s, a): quantile_state(1 - a, eta_sub[s]) for s in (False, True) for a in R.ALPHAS}
    u_p = {s: quantile_state(0.8, eta_sub[s]) for s in (False, True)}
    rows = []
    for n in range(N):
        rec = one_past(rng)
        pred, s = rec.pop("pred"), rec["state"]
        G = lambda u: float(pred @ F_given_eta(u, GRID))  # noqa: E731
        Fs = lambda u: float(F_state(u, eta_sub[s]))       # noqa: E731
        if rec.get("pooled_cert"):
            q = rec.pop("pooled_q")
            rec.update(pooled_cov_state=Fs(q), pooled_cov_past=G(q))
        if rec.get("offset_hi_cert"):
            q = rec.pop("offset_hi_q")
            rec.update(offset_hi_cov_state=Fs(q), offset_hi_cov_past=G(q))
        if rec.get("state_cert"):
            q = rec.pop("state_q")
            rec.update(state_cov_state=Fs(q), state_cov_past=G(q))
        if rec["alpha"] == rec["alpha"]:
            u = u_s[(s, rec["alpha"])]
            rec["D0"] = G(u) - Fs(u)
        rec["D0_pooled"] = G(u_p[s]) - Fs(u_p[s])
        rows.append(rec)
    d = pd.DataFrame(rows)
    for k in ("pooled_cert", "state_cert", "offset_lo_cert", "offset_hi_cert"):
        d[k] = d.get(k, pd.Series(False, index=d.index)).fillna(False).astype(bool)
    d["world"] = WORLD
    d.to_csv(os.path.join(OUT, f"sim2_{WORLD}_seed{SEED}.csv"), index=False)
    print(f"world {WORLD}: bad share of targets {d.state.mean():.3f}; F(bad) at the 0.8-quantile of F(good) "
          f"{F_state(u_p[False], eta_sub[True]):.3f}")
    for s, g in d.groupby("state"):
        c = g[g.state_cert]
        p = g[g.pooled_cert]
        prom = 1 - c.alpha
        print(f"  {'bad ' if s else 'good'}: n {len(g)}; state rule certified {g.state_cert.mean():.2f}, promise median {prom.median():.2f}, "
              f"fails given the state {((c.state_cov_state < prom).sum()) / len(g):.3f}, given the past {((c.state_cov_past < prom).sum()) / len(g):.3f}; "
              f"pooled fails given the state {((p.pooled_cov_state < 0.8).sum()) / len(g):.3f}, given the past {((p.pooled_cov_past < 0.8).sum()) / len(g):.3f}; "
              f"offset_lo fails given the state {((g.offset_lo_cert & (g.pooled_cov_state < g.offset_lo_promise)).sum()) / len(g):.3f}; "
              f"offset_hi certified {g.offset_hi_cert.mean():.2f} fails given the state {((g.offset_hi_cert & (g.offset_hi_cov_state < 0.8)).sum()) / len(g):.3f}; "
              f"P(D0 < -0.02) {(g.D0 < -0.02).mean():.3f}")
