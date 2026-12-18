"""Checks made in answer to reviews of the revised paper. Everything here is computed after the runs, from their stored
outputs or from the paper's formulas; no pre-specified run, rule or check is changed.

  runs_quarters   Run S: the two drift arms on identical series, quarters and days (the pre-specified comparison E1 takes
                  each arm on its own quarters), and how the 168 qualifying series split by number of low quarters.
  runs_burnin     Run S: certified days whose window reaches into the burn-in, from which phi and d were computed, and the
                  run's summaries on the days whose window lies after it.
  cycle           Run S: the measured weekly pattern averaged with the certificate's weights and with their squares (the
                  stored audit of calendar_posthoc.py), against the two allowances the run paid.
  dtaci           Run L: DtACI, announced by the protocol and stored in the run's report, and Table 5's body with it.
  noise           The water level at the menu's example under sharper valid forms of the noise term.
  lower_bound     Theorem 3(b) with the binary divergence in place of Pinsker's inequality: its constant, and an exact check
                  on i.i.d. scores (the best rule by the Neyman-Pearson lemma).
  grid            Theorem 5: the largest value the rate bound can take against the grid's largest value.

Usage: python revision_review_audits.py <supplement results dir> <output dir> [paper dir for tab_confirm3_body.tex]
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import binom, norm

BURN, QUARTER, MIN_DAYS = 180, 90, 90
SHORT = {"PJM PJME": "PJM East", "PJM PJMW": "PJM West", "PJM PJM_Load": "PJM total", "PJM COMED": "ComEd", "PJM DAYTON": "Dayton", "PJM DEOK": "Duke OH/KY",
         "PJM DOM": "Dominion", "PJM DUQ": "Duquesne", "PJM EKPC": "East Kentucky", "PJM FE": "FirstEnergy", "PJM NI": "Northern Illinois"}


def _daily(R4, cols):
    for c in cols:
        d = pd.read_csv(os.path.join(R4, f"daily_col{c:03d}.csv.gz")); d["q"] = (d.day - BURN) // QUARTER
        yield c, d


def runs_quarters(R4):
    Q = pd.read_csv(os.path.join(R4, "quarters.csv")); S = pd.read_csv(os.path.join(R4, "summary.csv"))
    cols = sorted(S[(S.arm == "primary") & (S.certified_days >= MIN_DAYS)].column)
    qp = Q[Q.arm == "primary"]; ql = Q[(Q.arm == "long window") & Q.column.isin(cols)]
    low = qp[qp.rule < 0.8].groupby("column").size(); nq = qp.groupby("column").size().reindex(cols).fillna(0).astype(int)
    rows = []
    for c, d in _daily(R4, cols):
        cp = d[d["cert_primary"] == True]
        gp = cp.groupby("q").agg(n=("day", "size")); gp = gp[gp.n >= QUARTER // 2]
        both = d[(d["cert_primary"] == True) & (d["cert_long window"] == True)]
        gb = both.groupby("q").agg(nb=("day", "size"), prim=("cov_primary", "mean"), long=("cov_long window", "mean"))
        g = gp.join(gb, how="left"); g["column"] = c; rows.append(g.reset_index())
    G = pd.concat(rows, ignore_index=True); assert G.nb.notna().all()
    return dict(qualifying=len(cols), own_quarters_primary=len(qp), own_low_primary=int((qp.rule < 0.8).sum()),
                own_quarters_tenth=len(ql), own_low_tenth=int((ql.rule < 0.8).sum()), own_share_tenth=100 * float((ql.rule < 0.8).mean()),
                matched_quarters=len(G), matched_days_kept=float((G.nb / G.n).mean()), matched_low_primary=int((G.prim < 0.8).sum()),
                matched_low_tenth=int((G.long < 0.8).sum()), matched_share_tenth=100 * float((G.long < 0.8).mean()),
                series_no_quarter=int((nq == 0).sum()), series_no_low=int(((nq > 0) & ~nq.index.isin(low.index)).sum()),
                series_by_low={int(k): int(v) for k, v in low.value_counts().sort_index().items()})


def runs_burnin(R4):
    S = pd.read_csv(os.path.join(R4, "summary.csv")); cols = sorted(S[(S.arm == "primary") & (S.certified_days >= MIN_DAYS)].column); parts = []
    for c, d in _daily(R4, cols):
        cp = d[d["cert_primary"] == True]
        parts.append(cp.assign(reaches=(cp.day - cp.active) < BURN)[["column", "day", "q", "active", "reaches", "cov_primary"]])    # the window of day i is the `active` days before it
    D = pd.concat(parts, ignore_index=True); out = dict(certified_days=len(D), reaching=int(D.reaches.sum()), reaching_share=100 * float(D.reaches.mean()),
                                                        last_reaching_evaluation_day=int(D[D.reaches].day.max()) - BURN, active_median=float(D.active.median()), active_max=int(D.active.max()))
    for key, x in (("reaching", D[D.reaches]), ("after", D[~D.reaches])):
        by = x.groupby("column").agg(n=("day", "size"), cov=("cov_primary", "mean")); by = by[by.n >= 30]
        qq = x.groupby(["column", "q"]).agg(n=("day", "size"), cov=("cov_primary", "mean")).reset_index(); qq = qq[qq.n >= QUARTER // 2]
        out[key + "_split"] = dict(days=len(x), series=len(by), cov_min=float(by["cov"].min()), cov_median=float(by["cov"].median()), series_below=int((by["cov"] < 0.8).sum()),
                                   quarters=len(qq), quarters_below=int((qq["cov"] < 0.8).sum()), quarters_below_share=100 * float((qq["cov"] < 0.8).mean()))
    return out


def cycle(CAL):
    C = pd.read_csv(os.path.join(CAL, "calendar_term_posthoc.csv")); q = lambda s: [float(v) for v in s.quantile([0.5, 0.9, 1.0])]
    return dict(series=len(C), weights=q(C.actual), squared_weights=q(C.actual_v2), lemma_weights=q(C.bound), lemma_squared=q(C.bound_v2), e_level=q(C.e_w), e_variance=q(C.e_v),
                exceed_level=int((C.actual > C.e_w).sum()), exceed_variance=int((C.actual_v2 > C.e_v).sum()),
                largest_share_of_e=float((C.actual / C.e_w).max()), largest_share_of_e_variance=float((C.actual_v2 / C.e_v).max()),
                lemma_above_e=int((C.bound > C.e_w).sum()), lemma_above_e_variance=int((C.bound_v2 > C.e_v).sum()))


def dtaci(R3, paper=None):
    r = pd.read_csv(os.path.join(R3, "report.csv")); out = {}
    for a in (0.2, 0.1):
        x = r[np.isclose(r.alpha, a)]
        out[str(a)] = dict(rows=len(x), dtaci_flag=[float(x.dtaci_flag.min()), float(x.dtaci_flag.max())], aci_flag=[float(x.aci_flag.min()), float(x.aci_flag.max())],
                           dtaci_width=[float(x.dtaci_width.min()), float(x.dtaci_width.max())], aci_width=[float(x.aci_width.min()), float(x.aci_width.max())],
                           dtaci_cov=[float(x.dtaci_cov.min()), float(x.dtaci_cov.max())], dtaci_fewer_flags=int((x.dtaci_flag < x.aci_flag).sum()))
    if paper:
        f = lambda v, n=3: "--" if not np.isfinite(v) else f"{v:.{n}f}"; lines = []
        for a in sorted(r.alpha.unique(), reverse=True):
            if a != max(r.alpha): lines.append("\\midrule")
            for _, x in r[r.alpha == a].iterrows():
                lines.append(" & ".join([SHORT.get(x.dataset, x.dataset.replace("PJM ", "")), f"{x.phi0:g}, {x.gap0:g}", f"{x.certified:.0f}", f(x.level, 2), f(x["cov"]), f(x.flag, 1), f(x.width, 2), f(x.year_min, 2),
                                         f(x.split_cov), f(x.split_flag, 1), f(x.win_flag, 1), f(x.win_width, 2), f(x.aci_flag, 1), f(x.aci_width, 2), f(x.dtaci_flag, 1), f(x.dtaci_width, 2),
                                         f(x.qt_flag, 1), f(x.qt_width, 2), f"{x.bounds_hold_certified:.0f}"]) + " \\\\")
        open(os.path.join(paper, "tab_confirm3_body.tex"), "w").write("\n".join(lines) + "\n")
    return out


def noise(al=0.2, phi=2.0, b=24, Dl=3e-4, delta=0.1):
    """The smallest mu with V(mu) >= kappa^2(mu) for costs k Delta, under: the paper's constant (Bernstein form, variance proxy
    alpha + mu); Freedman's inequality in its original (Bennett) form; the variance bound (alpha + mu)(1 - alpha - mu), valid
    since q(1 - q) increases on [0, 1/2]; both; and a normal quantile with variance phi alpha (1 - alpha) / b (not valid)."""
    L = math.log(1 / delta); h = lambda u: (1 + u) * math.log(1 + u) - u
    def V(mu):
        k = np.arange(1, int(mu / Dl) + 2); return float((np.clip(mu - k * Dl, 0, None) ** 2).sum())
    def kap(mu, form, one):
        c = mu * (1.0 if one else al + mu); a = phi / b * (al + mu); a2 = a * (1 - al - mu)
        return {"paper": 2 * L * (a + c / 3), "bennett": L * c * c / (a * h(c / a)), "variance": 2 * L * (a2 + c / 3), "both": L * c * c / (a2 * h(c / a2)),
                "normal": norm.ppf(1 - delta) ** 2 * phi * al * (1 - al) / b}[form]
    def solve(form, one):
        lo, hi = 1e-4, 0.3
        for _ in range(80):
            m = (lo + hi) / 2
            lo, hi = (lo, m) if V(m) >= kap(m, form, one) else (m, hi)
        return hi
    out = {}
    for one in (False, True):
        base = solve("paper", one)
        out["budget on average (qbar = 1)" if one else "budget period by period"] = {f: dict(mu=solve(f, one), window_days=int(solve(f, one) / Dl), ratio_to_paper=solve(f, one) / base)
                                                                                      for f in ("paper", "bennett", "variance", "both", "normal")}
    return out


def _kl(a, b):
    return (a * math.log(a / b) if a > 0 else 0.0) + ((1 - a) * math.log((1 - a) / (1 - b)) if a < 1 else 0.0)


def lower_bound():
    """Theorem 3(b). Validity in the tilted world gives P1(A) <= delta for A = {the output is below the tilted quantile}; data
    processing gives kl(P0(A), P1(A)) <= KL(P0 || P1) <= 2 V / (alpha (1 - alpha)); so P0(A) <= 1/2 once
    V <= alpha (1 - alpha) L_delta / 4 with L_delta = 2 kl(1/2, delta) = log(1 / (4 delta (1 - delta))). The exact check takes
    n i.i.d. scores, all tilted by h (V = n h^2): the count of scores below the p-quantile is sufficient, and the rule that
    maximises P0(A) under P1(A) <= delta is the randomised likelihood-ratio test."""
    def best(n, p, h, delta):
        k = np.arange(n + 1)[::-1]; f0 = binom.pmf(k, n, p); f1 = binom.pmf(k, n, p - h); c1 = np.cumsum(f1); j = int(np.searchsorted(c1, delta, side="right"))
        return float(f0[:j].sum() + ((delta - (c1[j - 1] if j else 0.0)) / f1[j] * f0[j] if j <= n else 0.0))
    g = np.linspace(1e-4, 1 - 1e-4, 300); out = dict(inequality_min=min(_kl(a, b) - (a * math.log(1 / b) - math.log(2)) for a in g for b in g), cases=[])
    out["L_delta"] = {str(d): math.log(1 / (4 * d * (1 - d))) for d in (0.1, 1 / 16, 0.05, 0.01, 0.001)}
    out["L_delta_over_L"] = {str(d): math.log(1 / (4 * d * (1 - d))) / math.log(1 / d) for d in (0.1, 1 / 16, 0.05, 0.01, 0.001)}
    for alpha, h, delta in ((0.1, 0.05, 0.1), (0.2, 0.05, 0.1), (0.2, 0.1, 0.1), (0.1, 0.02, 0.01), (0.2, 0.05, 0.01), (0.2, 0.05, 0.001)):
        p = 1 - alpha; L = math.log(1 / delta); Ld = math.log(1 / (4 * delta * (1 - delta)))
        n_new = int(alpha * (1 - alpha) * Ld / (4 * h * h)); n_old = int(alpha * (1 - alpha) / (4 * h * h))
        n_half = next(n for n in range(1, 200000) if best(n, p, h, delta) > 0.5)
        out["cases"].append(dict(alpha=alpha, h=h, delta=delta, n_needed_new=n_new, best_P0_at_new=best(max(n_new, 1), p, h, delta), n_needed_old=n_old, best_P0_at_old=best(max(n_old, 1), p, h, delta),
                                 n_exact_half=n_half, n_enough_one_sided=math.ceil(min(0.5, 2 * (alpha + h)) * L / (h * h))))
        assert out["cases"][-1]["best_P0_at_new"] <= 0.5 and out["cases"][-1]["best_P0_at_old"] <= 0.5 + delta
    return out


def grid(M=2, delta=0.1):
    """Theorem 5 rounds the rate bound M (D-hat + 2 omega) / l up on a grid. D-hat <= 1, so the bound is at most
    M (1 + 2 omega) / l; a grid that reaches this value never fails to round."""
    top = 1e-6 * 2 ** (40 / 2); rows = []
    for J, b, what in ((100, 1000, "synthetic study"), (909, 48, "reversal study"), (540, 24, "540 days of 24 scores"), (60, 24, "60 days of 24 scores"), (8, 24, "8 days of 24 scores")):
        l = J // 2; Q = math.ceil(math.sqrt(l * b)); om = math.sqrt(math.log(8 * Q / delta) / (2 * l * b)) + 1 / Q
        rows.append(dict(setting=what, J=J, b=b, l=l, omega=om, largest_rate_bound=M * (1 + 2 * om) / l, inside=bool(M * (1 + 2 * om) / l <= top)))
    J, l, g = 1_000_000, 500_000, (1e-10, 2e-10); Q = math.ceil(math.sqrt(l)); om = math.sqrt(math.log(8 * Q / delta) / (2 * l)) + 1 / Q
    k2 = min(0.5, 6 * (math.e - 2) * 0.2) * math.log(2 * len(g) / delta); env = 2 * max(M * 4 * om / l, g[0]); mu0 = (3 * k2 * env) ** (1 / 3) + env + math.sqrt(k2 / J)
    return dict(grid_top=top, settings=rows, short_grid_example=dict(grid=list(g), smallest_rate_bound=M * 2 * om / l, over_coverage_of_infinity=0.2, stated_bound=min(0.2, 2 * mu0)))


if __name__ == "__main__":
    res, out = sys.argv[1:3]; paper = sys.argv[3] if len(sys.argv) > 3 else None; os.makedirs(out, exist_ok=True)
    R4, R3, CAL = (os.path.join(res, d) for d in ("confirm4", "confirm3", "calendar"))
    A = dict(runs_quarters=runs_quarters(R4), runs_burnin=runs_burnin(R4), cycle=cycle(CAL), dtaci=dtaci(R3, paper), noise=noise(), lower_bound=lower_bound(), grid=grid())
    json.dump(A, open(os.path.join(out, "review_audits.json"), "w"), indent=1)
    print(json.dumps(A, indent=1))
