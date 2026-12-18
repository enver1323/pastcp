"""Round 6: the account of the state's effect. Reads the daily files of revision_state_menu.py and measures the terms of the
paper's identity instead of counting series on one side of a promise.

For every series, on the pooled threshold (weights by age, level 0.8 plus margin):
  E_i      the state's effect of a bad day: mean coverage over all certified days less mean coverage over certified bad days.
           A paired contrast within the series: the slack of the certificate, common to both means, cancels.
  budget   what a rule sets aside for it: nothing (ignore), the stated offset c0_i (state), the state's own past (certify).
  unpaid   E_i - c0_i for the stated offset.
For every rule and state:
  margin   a series' mean coverage less its promise over the state's certified days; the mean over series.
  parity   margin after bad days less half the margin after good days: a rule that treats the state keeps at least half its
           protection after a bad day; a rule that spends its margin on the state's effect does not.
Intervals: 95% percentile bootstrap that resamples 28-day calendar blocks jointly for all series (dependence between a series'
days and between series on the same days), and a two-way version that also resamples series.
Share of series truly below a promise (model-based, disclosed as such): true margins taken as normal across series, their
variance from the covariance of two halves of the calendar (odd and even blocks), whose noise is independent.
Sufficiency: the shortfall of a state relative to a refinement, the state's mean margin less the mean margin in a cell known
in advance (days since the last bad day; a run of bad days; the weekday), pooled over series-days, with block intervals.

Usage: python revision_state_account.py MENU_DIR OUT [--runs RUNS_DIR] [--drops DROPS_CSV] [--calendar-only]
  --runs   Run S's daily files (electricity only): adds Run S as a rule.
  --drops  raw burn-in drops per series (revision_offset_raw.py): adds the sensitivity to the offset's safety factor.
  --calendar-only  primary intervals from calendar blocks alone (few series).
"""
import glob
import json
import math
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

BURN, BLOCK, MIN_DAYS, MIN_STATE, R_BOOT, SEED = 180, 28, 90, 20, 2000, 20261215
RULES = {"pooled": ("pooled_cert", "pooled_cov", "pooled_promise"), "offset_lo": ("offset_lo_cert", "offset_lo_cov", "offset_lo_promise"),
         "offset_hi": ("offset_hi_cert", "offset_hi_cov", "offset_hi_promise"), "state": ("state_cert", "state_cov", "state_promise")}
FACTORS = (0.0, 0.5, 1.0, 1.25, 1.5, 2.0)


def load(menu, runs=None):
    D = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(menu, "menu_col*.csv.gz")))], ignore_index=True)
    for k in ("bad", "pooled_cert", "offset_lo_cert", "offset_hi_cert", "state_cert"):
        D[k] = D[k].astype(str) == "True"
    D["pooled_promise"] = 0.8
    D["offset_hi_promise"] = 0.8
    rules = dict(RULES)
    if runs:
        P = pd.concat([pd.read_csv(f, usecols=["column", "day", "cert_primary", "cov_primary"])
                       for f in sorted(glob.glob(os.path.join(runs, "daily_col*.csv.gz")))], ignore_index=True)
        P["cert_primary"] = P["cert_primary"].astype(str) == "True"
        D = D.merge(P, on=["column", "day"], how="left")
        D["cert_primary"] = D["cert_primary"].fillna(False).astype(bool)
        D["runS_promise"] = 0.8
        rules["runS"] = ("cert_primary", "cov_primary", "runS_promise")
    D = D.sort_values(["column", "day"]).reset_index(drop=True)
    D["block"] = (D["day"] - BURN) // BLOCK
    last, prev = {}, {}
    since = np.full(len(D), np.nan)
    col, day, bad = D["column"].to_numpy(), D["day"].to_numpy(), D["bad"].to_numpy()
    prevbad = np.zeros(len(D), bool)
    for k in range(len(D)):
        c = col[k]
        prevbad[k] = prev.get(c, False)
        if bad[k]:
            last[c] = day[k]
        if c in last:
            since[k] = day[k] - last[c]
        prev[c] = bool(bad[k])
    D["since"], D["prevbad"] = since, prevbad
    return D, rules


class Blocks:
    """Per-series, per-block sums and counts of a value on a mask; means under any block weights."""

    def __init__(self, D):
        self.series = np.sort(D["column"].unique())
        self.idx = pd.Series(np.arange(len(self.series)), index=self.series)
        self.nb = int(D["block"].max()) + 1
        self.i = self.idx.loc[D["column"]].to_numpy()
        self.b = D["block"].to_numpy()

    def sums(self, value, mask):
        S = np.zeros((len(self.series), self.nb))
        N = np.zeros_like(S)
        m = np.asarray(mask) & np.isfinite(np.asarray(value, float))
        np.add.at(S, (self.i[m], self.b[m]), np.asarray(value, float)[m])
        np.add.at(N, (self.i[m], self.b[m]), 1.0)
        return S, N


def means(SN, W, min_n=MIN_STATE):
    """Per-series means for each column of block weights W (nb x R); NaN for series with fewer than min_n days in the data."""
    S, N = SN
    ok = N.sum(1) >= min_n
    with np.errstate(invalid="ignore", divide="ignore"):
        M = (S @ W) / (N @ W)
    M[~ok] = np.nan
    return M


def ci(x):
    x = x[np.isfinite(x)]
    if len(x) == 0:                                   # a quantity with no eligible series: no interval (added after the sixth run's
        return [float("nan"), float("nan")]           # first launch stopped here; see isone_deviation.md)
    return [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]


def summarise(per_series, I):
    """per_series: (n, 1 + R), column 0 the data, the others block replicates. Returns the mean over series with calendar-block
    and two-way intervals."""
    est = float(np.nanmean(per_series[:, 0]))
    cal = np.nanmean(per_series[:, 1:], axis=0)
    two = np.nanmean(per_series[:, 1:][I, np.arange(I.shape[1])], axis=0)
    return dict(est=est, ci_cal=ci(cal), ci_two=ci(two), n=int(np.isfinite(per_series[:, 0]).sum()))


def share_below(SN, nb, rng, min_n=MIN_STATE):
    """Model-based share of series whose true mean is below zero: normal heterogeneity, variance from two calendar halves."""
    wa = (np.arange(nb) % 2 == 0).astype(float)[:, None]
    full, a, b = means(SN, np.ones((nb, 1)), min_n)[:, 0], means(SN, wa, 0)[:, 0], means(SN, 1 - wa, 0)[:, 0]
    ok = np.isfinite(full) & np.isfinite(a) & np.isfinite(b)
    full, a, b = full[ok], a[ok], b[ok]
    if len(full) < 10:
        return dict(est=None, ci=None, tau=None)

    def est(ix):
        mu, tau2 = full[ix].mean(), np.cov(a[ix], b[ix])[0, 1]
        return (float(norm.cdf(-mu / math.sqrt(tau2))) if tau2 > 0 else float(mu < 0)), tau2
    e, tau2 = est(np.arange(len(full)))
    boot = [est(rng.integers(0, len(full), len(full)))[0] for _ in range(1000)]
    return dict(est=e, ci=[float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))], tau=float(math.sqrt(max(tau2, 0))))


def run(menu, out, runs=None, drops=None, calendar_only=False):
    os.makedirs(out, exist_ok=True)
    rng = np.random.default_rng(SEED)
    D, rules = load(menu, runs)
    B = Blocks(D)
    n, nb = len(B.series), B.nb
    W = np.column_stack([np.ones(nb)] + [np.bincount(rng.integers(0, nb, nb), minlength=nb).astype(float) for _ in range(R_BOOT)])
    I = np.column_stack([rng.integers(0, n, n) for _ in range(R_BOOT)])
    key = "ci_cal" if calendar_only else "ci_two"
    qual = {r: set(D.groupby("column")[c].sum().pipe(lambda x: x[x >= MIN_DAYS].index)) for r, (c, _, _) in rules.items()}
    common = set.intersection(*[qual[r] for r in RULES])
    keep = np.isin(B.series, sorted(common))
    res = dict(series=int(n), common=int(keep.sum()), blocks=int(nb), block_days=BLOCK, interval=key,
               qualifying={r: len(q) for r, q in qual.items()})
    good, bad = ~D["bad"].to_numpy(), D["bad"].to_numpy()

    def restrict(M, extra=None):
        M = M.copy()
        M[~(keep if extra is None else keep & extra)] = np.nan
        return M

    # --- the state's effect on the pooled threshold
    pc = D["pooled_cert"].to_numpy()
    cov_all = means(B.sums(D["pooled_cov"], pc), W)
    cov_bad = means(B.sums(D["pooled_cov"], pc & bad), W)
    cov_good = means(B.sums(D["pooled_cov"], pc & good), W)
    E = restrict(cov_all - cov_bad)
    res["effect"] = summarise(E, I)
    res["effect_vs_good"] = summarise(restrict(cov_good - cov_bad), I)
    e0 = E[:, 0][np.isfinite(E[:, 0])]
    res["effect"]["share_positive"] = float(np.mean(e0 > 0))
    res["effect"]["share_positive_lower_bound"] = float(max(2 * np.mean(e0 > 0) - 1, 0))
    res["pooled_level"] = float(D.loc[D["pooled_cert"], "pooled_level"].median())
    res["pooled_cov_all"] = summarise(restrict(cov_all), I)
    c0 = D.groupby("column")["c0_bad"].first().reindex(B.series).to_numpy()
    res["offset"] = dict(median=float(np.nanmedian(c0[keep])), mean=float(np.nanmean(c0[keep])))
    unpaid = restrict(E - c0[:, None])
    res["unpaid"] = summarise(unpaid, I)
    u0 = unpaid[:, 0][np.isfinite(unpaid[:, 0])]
    res["unpaid"]["share_exceeded"] = float(np.mean(u0 > 0))

    # --- margins, parity, share truly below, significance counts, per rule
    res["rules"] = {}
    for r, (cc, cv, pr) in rules.items():
        cert = D[cc].to_numpy()
        val = D[cv] - D[pr]
        extra = np.isin(B.series, sorted(qual[r])) if r == "runS" else None
        out_r = dict(series=int((keep if extra is None else keep & extra).sum()))
        M = {}
        for lab, st in (("good", good), ("bad", bad)):
            SN = B.sums(val, cert & st)
            mask = keep if extra is None else keep & extra
            SNk = (SN[0][mask], SN[1][mask])
            M[lab] = restrict(means(SN, W), extra)
            s = summarise(M[lab], I)
            d = D[cert & st & D["column"].isin(B.series[mask])]
            g = d.assign(m=(d[cv] - d[pr])).groupby("column")["m"]
            t = pd.DataFrame({"mean": g.mean(), "sd": g.std(), "n": g.size()})
            t = t[t["n"] >= MIN_STATE]
            s.update(share_certified=float(D.loc[st & D["column"].isin(B.series[mask]), cc].mean()),
                     promise_median=float(d[pr].median()) if len(d) else None, coverage=float(d[cv].mean()) if len(d) else None,
                     below=int((t["mean"] < 0).sum()), sig_iid=int((t["mean"] < -2 * t["sd"] / np.sqrt(t["n"])).sum()),
                     truly_below=share_below(SNk, nb, rng))
            out_r[lab] = s
        out_r["parity"] = summarise(M["bad"] - 0.5 * M["good"], I)
        out_r["bad_minus_good"] = summarise(M["bad"] - M["good"], I)
        res["rules"][r] = out_r

    # --- sensitivity of the stated offset (lower promise) to its safety factor
    if drops:
        dr = pd.read_csv(drops).set_index("column").reindex(B.series)
        res["factors"] = {}
        SNb = B.sums(D["pooled_cov"], pc & bad)
        mb = means(SNb, W)
        for f in FACTORS:
            c0f = np.where(dr["drop_bad"] > 0, np.ceil(100 * f * dr["drop_bad"] - 1e-9) / 100, 0.0)
            c0f[~np.isfinite(dr["drop_bad"].to_numpy())] = np.nan
            margin = restrict(mb - 0.8 + c0f[:, None])
            s = summarise(margin, I)
            shift = (SNb[0][keep] + (c0f[keep, None] - 0.8) * SNb[1][keep], SNb[1][keep])
            ok = np.isfinite(c0f[keep])
            s.update(offset_mean=float(np.nanmean(c0f[keep])), promise_median=float(0.8 - np.nanmedian(c0f[keep])),
                     below=int(np.sum(margin[:, 0] < 0)), unpaid=summarise(restrict(E - c0f[:, None]), I),
                     share_exceeded=float(np.nanmean((E[:, 0] - c0f > 0)[np.isfinite(E[:, 0] - c0f)])),
                     truly_below=share_below((shift[0][ok], shift[1][ok]), nb, rng))
            res["factors"][f"{f:g}"] = s

    # --- sufficiency: the shortfall of a state relative to refinements known in advance
    since, prevbad, wd = D["since"].to_numpy(), D["prevbad"].to_numpy(), (D["day"] % 7).to_numpy()
    in_common = D["column"].isin(B.series[keep]).to_numpy()
    fam = {"good": {"days since the last bad day": [("first good day after a bad one", since == 1), ("2--3 days after", (since >= 2) & (since <= 3)),
                                                    ("4--7 days after", (since >= 4) & (since <= 7)), ("8--30 days after", (since >= 8) & (since <= 30)),
                                                    ("over 30 days after", since > 30)],
                    "the weekday": [(f"place {p} in the week", wd == p) for p in range(7)]},
           "bad": {"a run of bad days": [("first bad day", ~prevbad), ("second or later bad day in a row", prevbad)],
                   "the weekday": [(f"place {p} in the week", wd == p) for p in range(7)]}}

    def pooled_mean(value, mask):
        S, N = B.sums(value, mask & in_common)
        return (S.sum(0) @ W) / (N.sum(0) @ W), int(N.sum())
    res["sufficiency"] = {}
    for r in ("state", "pooled"):
        cc, cv, pr = rules[r]
        cert, val = D[cc].to_numpy(), D[cv] - D[pr]
        for lab, st in (("good", good), ("bad", bad)):
            base, n_base = pooled_mean(val, cert & st)
            for name, cells in fam[lab].items():
                short, sizes = [], []
                for cname, cm in cells:
                    m, k = pooled_mean(val, cert & st & cm)
                    short.append(base - m)
                    sizes.append(k)
                short = np.array(short)
                if not np.isfinite(short[:, 0]).any():                # no certified day of this state: nothing to compare
                    res["sufficiency"][f"{r}|{lab}|{name}"] = dict(state_margin=float("nan"), days=n_base, worst_cell="--", cell_days=0,
                                                                     shortfall=float("nan"), ci=[float("nan"), float("nan")], cells={})
                    continue
                j = int(np.nanargmax(short[:, 0]))
                res["sufficiency"][f"{r}|{lab}|{name}"] = dict(state_margin=float(base[0]), days=n_base, worst_cell=cells[j][0], cell_days=sizes[j],
                                                                 shortfall=float(short[j, 0]), ci=ci(np.nanmax(short[:, 1:], axis=0)),
                                                                 cells={c[0]: float(base[0] - s) for c, s in zip(cells, short[:, 0])})
    # the trivial state (no conditioning) relative to the one-day state and to a run of bad days, on the pooled threshold
    val = D["pooled_cov"] - 0.8
    base, n_base = pooled_mean(val, pc)
    for name, cm in (("the previous day was bad", bad), ("a second or later bad day in a row", bad & prevbad)):
        m, k = pooled_mean(val, pc & cm)
        res["sufficiency"][f"none|all|{name}"] = dict(state_margin=float(base[0]), days=n_base, worst_cell=name, cell_days=k,
                                                        shortfall=float((base - m)[0]), ci=ci((base - m)[1:]))
    json.dump(res, open(os.path.join(out, "account.json"), "w"), indent=1)
    return res


def fmt(s, key, d=3):
    if s["est"] is None or s["est"] != s["est"]:
        return "--"
    return f"${s['est']:+.{d}f}$ ({s[key][0]:+.{d}f}, {s[key][1]:+.{d}f})"


def f2(v):
    return "--" if v is None or v != v else f"{v:.2f}"


def tex(res, out, order=("pooled", "offset_lo", "offset_hi", "state", "runS")):
    key = res["interval"]
    cols = [r for r in order if r in res["rules"]]
    R = res["rules"]
    budget = {"pooled": "nothing", "offset_lo": f"offset, {res['offset']['mean']:.3f}", "offset_hi": f"offset, {res['offset']['mean']:.3f}",
              "state": "its own past", "runS": "label gap"}

    def tb(x):
        t = x["truly_below"]
        return "--" if t["est"] is None else f"{100 * t['est']:.0f}\\% ({100 * t['ci'][0]:.0f}--{100 * t['ci'][1]:.0f})"
    rows = [("set aside for a bad day's effect", [budget[c] for c in cols]),
            ("series", [str(R[c]["series"]) for c in cols]),
            ("\\emph{after a good day}: days certified", [f"{100 * R[c]['good']['share_certified']:.0f}\\%" for c in cols]),
            ("\\quad promise (median)", [f2(R[c]["good"]["promise_median"]) for c in cols]),
            ("\\quad margin, mean over series", [fmt(R[c]["good"], key) for c in cols]),
            ("\\emph{after a bad day}: days certified", [f"{100 * R[c]['bad']['share_certified']:.0f}\\%" for c in cols]),
            ("\\quad promise (median)", [f2(R[c]["bad"]["promise_median"]) for c in cols]),
            ("\\quad margin, mean over series", [fmt(R[c]["bad"], key) for c in cols]),
            ("\\quad less half the good-day margin", [fmt(R[c]["parity"], key) for c in cols]),
            ("\\quad series truly below (model)", [tb(R[c]["bad"]) for c in cols])]
    with open(os.path.join(out, "tab_account_body.tex"), "w") as fh:
        for lab, vals in rows:
            fh.write(lab + " & " + " & ".join(vals) + "\\\\\n")
    if "factors" in res:
        with open(os.path.join(out, "tab_factor_body.tex"), "w") as fh:
            for f, s in res["factors"].items():
                t = s["truly_below"]
                fh.write(f"{f} & {s['offset_mean']:.3f} & {s['promise_median']:.2f} & {fmt(s['unpaid'], key)} & {100 * s['share_exceeded']:.0f}\\% & "
                         f"{fmt(s, key)} & {'--' if t['est'] is None else f'{100 * t[chr(101) + chr(115) + chr(116)]:.0f}'}\\%\\\\\n")
    with open(os.path.join(out, "tab_suffladder_body.tex"), "w") as fh:
        names = {"none": "no state (pooled threshold)", "state": "the previous day's tail (certified)", "pooled": "the previous day's tail (pooled threshold)"}
        for k, s in res["sufficiency"].items():
            r, lab, fam = k.split("|")
            if r == "pooled":
                continue
            where = "all days" if lab == "all" else f"after a {lab} day"
            fh.write(f"{names[r]}, {where} & {fam} & {s['worst_cell']} & ${s['shortfall']:+.3f}$ ({s['ci'][0]:+.3f}, {s['ci'][1]:+.3f})\\\\\n")


if __name__ == "__main__":
    a = sys.argv[1:]
    pos = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in ("--runs", "--drops"))]
    opt = {k: a[a.index(k) + 1] for k in ("--runs", "--drops") if k in a}
    r = run(pos[0], pos[1], opt.get("--runs"), opt.get("--drops"), "--calendar-only" in a)
    tex(r, pos[1])
    key = r["interval"]
    print(f"series {r['series']}, common {r['common']}, blocks {r['blocks']}; pooled level {r['pooled_level']:.3f}; overall coverage {r['pooled_cov_all']['est']:.3f}")
    print(f"state's effect of a bad day: {r['effect']['est']:.3f} {r['effect'][key]} (calendar {r['effect']['ci_cal']}); positive on "
          f"{100 * r['effect']['share_positive']:.0f}% of series (lower bound for truly positive {100 * r['effect']['share_positive_lower_bound']:.0f}%)")
    print(f"stated offset mean {r['offset']['mean']:.3f}; unpaid {r['unpaid']['est']:+.3f} {r['unpaid'][key]}; exceeded on {100 * r['unpaid']['share_exceeded']:.0f}% of series")
    for name, x in r["rules"].items():
        for lab in ("good", "bad"):
            s = x[lab]
            print(f"  {name:9s} {lab:4s}: certified {100 * s['share_certified']:3.0f}%, promise {s['promise_median']}, margin {s['est']:+.3f} two-way {s['ci_two']} calendar {s['ci_cal']}; "
                  f"below {s['below']}, sig(iid) {s['sig_iid']} of {s['n']}; truly below {s['truly_below']}")
        print(f"  {name:9s} parity {x['parity']['est']:+.3f} {x['parity'][key]}; bad minus good {x['bad_minus_good']['est']:+.3f} {x['bad_minus_good'][key]}")
    for k, s in r["sufficiency"].items():
        print(f"  shortfall {k}: {s['shortfall']:+.3f} {s['ci']} worst: {s['worst_cell']} ({s['cell_days']} days)")
    if "factors" in r:
        for f, s in r["factors"].items():
            print(f"  factor {f}: offset {s['offset_mean']:.3f}, margin {s['est']:+.3f} {s[key]}, unpaid {s['unpaid']['est']:+.3f} {s['unpaid'][key]}, exceeded {100 * s['share_exceeded']:.0f}%, truly below {s['truly_below']}")
