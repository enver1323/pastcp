"""What past each rule selects for one prediction on a real series (the figure "what past each rule uses").

One electricity client series, one target hour: the first hour of a day in the bad state on which both the pooled certificate
(Theorem 1) and the certificate given the state (Theorem 2) were issued. For each rule, the weight it puts on each of the days
before, summed over the day's 24 scores. The days shown are the longest window of the two certificates, rounded up to 30
days; every rule is given those days:

  split        split conformal as run in this paper: every past score equally
  nexcp        NexCP as run on real data in this paper: 0.99^age per score over the last 20 days
  hopcpt       HopCPT (Auer et al., 2023), our re-implementation: a linear encoder of each hour's context (the forecaster's five
               features and its forecast, as the released configuration's context "features of the step and the forecast"); a
               Hopfield retrieval (softmax of scaled dot products between layer-normalised projections) over a memory of the
               scores of the days shown; trained on every earlier hour of the series that has a full memory before it, by the
               squared error between the retrieved mean score and the realised one. Same layers and loss as learned_methods.hopcpt_train of the supplement, with the
               context above, the larger memory, and minibatches of 256 queries (the full batch does not fit in memory);
               written in JAX (needs the package jax), 20 passes over the training queries.
  distmatch    DistMatch (Menadjiev et al., 2026), our re-implementation in the supplement (learned_methods.DistMatchForest:
               windows of 100 scores, KS statistic, 10 trees on bags of 90%, a quantile forest of 10 trees of depth 2 in the
               leaf), at the match threshold 0.1 of the released configuration (column distmatch) and at 0.5, the setting
               of the supplement's earlier runs (column distmatch_thr05), fitted on the (window, next score) pairs of the days shown and queried with
               the last 100 scores. A pair's weight is the mean over the trees of its weight in the leaf the query reaches. The
               KS statistics between all pairs of windows are computed exactly in C (checked here against the supplement's
               function on 50 rows).
  ours         the pooled certificate's weights (mu - k Delta)+ (Corollary 1), as revision_state_menu.py computes them
  ours_state   the weights of the certificate given the state (Theorem 2): (mu_s - k Delta)+ on past days in the same state

The series and day are picked by a rule, not by eye: the first column in file order with a bad day, at least 740 days into
its scores, on which both certificates were issued; of that column, the last such day.

The two learned rules are our re-implementations run in this paper's setting, not their authors' code or settings; the figure
shows the kind of past each rule draws on, and no coverage number is taken from them.

Usage: python past_selected.py SUPPLEMENT_CODE ELECTRICITY_FILE MENU_RESULTS OUT [K]
       (K = 0, the default, is the figure's series; K = k takes the (k+1)-th series that qualifies, for the table over series)
       (MENU_RESULTS: results_revision/state_menu; writes OUT/past_selected.csv and OUT/past_selected.json)
"""
import ctypes
import glob
import json
import math
import os
import subprocess
import sys
import tempfile
import time

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

HERE = os.path.dirname(os.path.abspath(__file__))
B, WIN, THRS, FIRST_DAY = 24, 100, (0.1, 0.5), 740

KS_C = r"""
/* Two-sample KS statistic between every pair of rows of a row-sorted n x m matrix, exact with ties: the largest gap between
   the two empirical CDFs over the points of both samples. */
void ks_all(const double *a, long n, long m, float *out) {
  #pragma omp parallel for schedule(dynamic, 16)
  for (long i = 0; i < n; i++) {
    out[i * n + i] = 0.0f;
    for (long j = i + 1; j < n; j++) {
      const double *x = a + i * m, *y = a + j * m; long p = 0, q = 0, best = 0;
      while (p < m || q < m) {
        double v = (q >= m || (p < m && x[p] <= y[q])) ? x[p] : y[q];
        while (p < m && x[p] == v) p++;
        while (q < m && y[q] == v) q++;
        long d = p > q ? p - q : q - p; if (d > best) best = d;
      }
      out[i * n + j] = out[j * n + i] = (float) best / (float) m;
    }
  }
}
"""


def ks_matrix(X):
    """All-pairs KS statistics between the rows of X (float32, n x n)."""
    tmp = tempfile.mkdtemp(); src, lib = os.path.join(tmp, "ks.c"), os.path.join(tmp, "ks.so")
    open(src, "w").write(KS_C)
    for flags in (["-fopenmp"], []):
        if subprocess.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", *flags, src, "-o", lib]).returncode == 0:
            break
    fn = ctypes.CDLL(lib).ks_all
    A = np.ascontiguousarray(np.sort(X, axis=1), dtype=np.float64); n, m = A.shape; out = np.empty((n, n), np.float32)
    fn(A.ctypes.data_as(ctypes.c_void_p), ctypes.c_long(n), ctypes.c_long(m), out.ctypes.data_as(ctypes.c_void_p))
    return out


def forecasts(A, total, col, b=B, start=168, train_days=28, lam=1.0):
    """The forecaster of confirmation4.scores, returning also the features and the forecasts (hours aligned with the scores)."""
    y = A[:, col].copy()
    X = np.column_stack([np.roll(y, k) for k in (1, 2, 24, 168)] + [np.roll((total - y) / (A.shape[1] - 1), 1)])
    n_days = (len(y) - start) // b; y, X = y[start:start + n_days * b], X[start:start + n_days * b]; yhat = np.full(len(y), np.nan)
    for d in range(train_days, n_days):
        tr = slice((d - train_days) * b, d * b); te = slice(d * b, (d + 1) * b)
        mu = X[tr].mean(0); sd = X[tr].std(0) + 1e-8; Z = (X[tr] - mu) / sd
        w = np.linalg.solve(Z.T @ Z + lam * np.eye(Z.shape[1]), Z.T @ (y[tr] - y[tr].mean()))
        yhat[te] = ((X[te] - mu) / sd) @ w + y[tr].mean()
    k = train_days * b
    return y[k:], X[k:], yhat[k:]


def hopcpt_weights(ctx, y, mem, epochs=20, batch=256, lr=1e-2, seed=0):
    """ctx (n + 1, d): the context of each step, the last row the target's; y (n,): the scores of the first n steps.
    Returns the retrieval weights of the target over the last mem scores, and the training loss against that of equal weights.
    Written in JAX (the supplement's learned_methods.py uses PyTorch for the same layers): linear encoder with dropout 0.5,
    query and key projections, a layer norm on each, softmax of the scaled dot products over the mem steps before the query,
    Adam on the squared error between the retrieved mean score and the realised one."""
    import jax
    import jax.numpy as jnp
    n, d = len(y), ctx.shape[1]; c = jnp.asarray(ctx, jnp.float32); yy = jnp.asarray(y, jnp.float32)
    rng = np.random.default_rng(seed); r = 1.0 / math.sqrt(d); scale = 1.0 / math.sqrt(d)
    u = lambda *shape: jnp.asarray(rng.uniform(-r, r, shape), jnp.float32)
    p = dict(We=u(d, d), be=u(d), Wq=u(d, d), Wk=u(d, d), gq=jnp.ones(d), bq=jnp.zeros(d), gk=jnp.ones(d), bk=jnp.zeros(d))
    pos = jnp.arange(n)

    def ln(x, g, b):
        return (x - x.mean(-1, keepdims=True)) / jnp.sqrt(x.var(-1, keepdims=True) + 1e-5) * g + b

    def assoc(p, z, zq, qi):
        """Rows: queries; columns: the n steps; weight only on the mem steps before each query."""
        q = ln(zq @ p["Wq"].T, p["gq"], p["bq"]); k = ln(z @ p["Wk"].T, p["gk"], p["bk"])
        ok = (pos[None, :] < qi[:, None]) & (pos[None, :] >= qi[:, None] - mem)
        return jax.nn.softmax(jnp.where(ok, scale * q @ k.T, -jnp.inf), axis=1)

    def loss(p, qi, mask):
        z = (c[:n] @ p["We"].T + p["be"]) * mask
        return jnp.mean((assoc(p, z, z[qi], qi) @ yy - yy[qi]) ** 2)

    step = jax.jit(jax.value_and_grad(loss))

    @jax.jit
    def errors(p, qi):
        z = c @ p["We"].T + p["be"]
        ok = (pos[None, :] < qi[:, None]) & (pos[None, :] >= qi[:, None] - mem)
        flat = (ok * yy[None, :]).sum(1) / mem
        return ((assoc(p, z[:n], z[qi], qi) @ yy - yy[qi]) ** 2).sum(), ((flat - yy[qi]) ** 2).sum()

    m1 = {k: jnp.zeros_like(v) for k, v in p.items()}; m2 = {k: jnp.zeros_like(v) for k, v in p.items()}; it = 0
    queries = np.arange(mem, n)
    for _ in range(epochs):
        perm = rng.permutation(queries)
        for s in range(0, len(perm) - batch + 1, batch):
            mask = jnp.asarray((rng.random((n, d)) >= 0.5) / 0.5, jnp.float32)
            _, g = step(p, jnp.asarray(perm[s:s + batch]), mask); it += 1
            for k in p:
                m1[k] = 0.9 * m1[k] + 0.1 * g[k]; m2[k] = 0.999 * m2[k] + 0.001 * g[k] ** 2
                p[k] = p[k] - lr * (m1[k] / (1 - 0.9 ** it)) / (jnp.sqrt(m2[k] / (1 - 0.999 ** it)) + 1e-8)
    fit = flat = 0.0; cnt = 0
    for s in range(0, len(queries) - batch + 1, batch):
        a, b_ = errors(p, jnp.asarray(queries[s:s + batch])); fit += float(a); flat += float(b_); cnt += batch
    z = c @ p["We"].T + p["be"]
    keys = ln(z[n - mem:n] @ p["Wk"].T, p["gk"], p["bk"]); qt = ln(z[n:] @ p["Wq"].T, p["gq"], p["bq"])
    A_t = jax.nn.softmax(scale * (keys @ qt[0]))
    return np.asarray(A_t, float), fit / cnt, flat / cnt


def by_day(w):
    """Per-score weights over the days shown (oldest first) -> per-day sums, indexed by days back 1, 2, ..."""
    return np.asarray(w, float).reshape(-1, B).sum(1)[::-1]


if __name__ == "__main__":
    CODE, DATA, MENU, OUT = sys.argv[1:5]
    sys.path.insert(0, HERE); sys.path.insert(0, os.path.abspath(CODE))
    import learned_methods as lm
    import revision_state_menu as M
    M.load_helpers(CODE)
    os.makedirs(OUT, exist_ok=True)

    # --- the series and day, by rule
    which = int(sys.argv[5]) if len(sys.argv) > 5 else 0                   # 0: the figure's series; k: the (k+1)-th that qualifies
    picks = []
    for f in sorted(glob.glob(os.path.join(MENU, "menu_col*.csv.gz"))):
        d = pd.read_csv(f); ok = d[(d.day >= FIRST_DAY) & d.bad & d.state_cert & d.pooled_cert]
        if len(ok):
            picks.append(ok.iloc[-1])
        if len(picks) > which:
            break
    pick = picks[which]
    col, i = int(pick.column), int(pick.day)
    A = pd.read_csv(DATA, header=None).to_numpy(float); total = A.sum(1)
    S = M.C4.scores(A, total, col); inp = M.series_inputs(S); bad = inp["bad"]
    y, X, yhat = forecasts(A, total, col)
    eps = np.concatenate(S)
    assert np.allclose(np.abs(y - yhat), eps), "the forecaster here is not the one that made the scores"
    t = i * B                                                              # the target: first hour of day i

    # --- ours: the weights revision_state_menu.run_series uses on day i, and its check
    ages = np.arange(1, min(i - M.BURN, M.NMAX) + 1)
    v_pool = np.clip(inp["mu_p"] - ages * M.DELTA, 0, None)
    out_p = M.certify(S, i, v_pool, ages, 0.2, inp["mu_p"], inp["phi"], M.L1, inp["g"])
    alpha_s, mu_s = inp["stated"][True]
    v_state = np.clip(mu_s - ages * M.DELTA, 0, None) * (bad[i - ages] == True)
    out_s = M.certify(S, i, v_state, ages, alpha_s, mu_s, inp["phis"][True], M.L2, inp["g"])
    assert bad[i] and out_p and out_s
    assert abs(out_p[0] - pick.pooled_level) < 1e-5 and abs(out_s[0] - pick.state_level) < 1e-5, "not the stored certificate"
    # the days shown: the longest window of the two certificates, rounded up to 30 days, and at least a year
    H = max(365, 30 * math.ceil(max(int(np.flatnonzero(v_pool > 0).max()), int(np.flatnonzero(v_state > 0).max()) + 1) / 30))
    assert H <= len(ages) and v_pool[H:].sum() == 0 and v_state[H:].sum() == 0 and i - H >= 100
    ours, ours_state = v_pool[:H], v_state[:H]
    hist = eps[t - H * B:t]

    # --- split conformal and NexCP as run in this paper
    split = np.full(H, float(B))
    nex = 0.99 ** np.arange(H * B, 0, -1, dtype=float); nex[:-20 * B] = 0.0

    # --- HopCPT
    t0 = time.time()
    feats = np.column_stack([X[:t + 1], yhat[:t + 1]])                     # every hour before the target, and the target's
    ctx = (feats - feats[:-1].mean(0)) / (feats[:-1].std(0) + 1e-8)
    hop, mse_fit, mse_flat = hopcpt_weights(ctx, eps[:t], H * B)
    t_hop = time.time() - t0

    # --- DistMatch
    t0 = time.time()
    e2 = eps[t - H * B - WIN:t]; win = sliding_window_view(e2, WIN); Xw, Yw = win[:-1], e2[WIN:]   # pair j: the score hist[j]
    assert len(Yw) == H * B and np.array_equal(Yw, hist)
    K = ks_matrix(Xw)
    rows = np.random.default_rng(0).choice(len(Xw), 50, replace=False)
    ks_gap = max(float(np.abs(lm.ks_one_to_many(Xw[r], Xw) - K[r]).max()) for r in rows)
    assert ks_gap < 1e-6, ks_gap

    class Forest(lm.DistMatchForest):
        """The supplement's forest on the precomputed KS matrix. _fit is the supplement's with two changes. The number of
        windows each candidate pivot matches is counted in blocks instead of one candidate at a time; the pivot is the same,
        the first with the largest count. And a node that receives no window becomes a leaf holding the pivots above it,
        as in the released code (tree.py); the supplement's version stops with an error there, a case that does not arise
        at threshold 0.5."""
        Kb = None

        def _row(self, j):
            return K[j]

        def _fit(self, gid):
            Kb = self.Kb; root = {}; q = [(root, np.arange(len(gid)), [])]
            while q:
                node, sub, parents = q.pop(); g = gid[sub]; n_items = len(sub)
                if n_items:
                    cnt = np.concatenate([Kb[g[s0:s0 + 2048]][:, g].sum(1) for s0 in range(0, n_items, 2048)])
                    piv = int(np.argmax(cnt)); r_mask = Kb[g[piv]][g]
                if n_items == 0 or r_mask.all():
                    node["leaf"] = [int(x) for x in gid[np.concatenate([sub, np.array(parents, dtype=int)]).astype(int)]]
                    continue
                left = sub[~r_mask]; right = np.setdiff1d(sub[r_mask], np.array([sub[piv]]))
                node["pivot"] = int(gid[sub[piv]]); node["left"], node["right"] = {}, {}
                q.append((node["left"], left, parents + [int(sub[piv])]))
                q.append((node["right"], right, parents + [int(sub[piv])]))
            return root

    xq = e2[-WIN:]; dms, dm_meta = {}, {}
    log = open(os.path.join(OUT, "past_selected_progress.log"), "w")
    for thr in THRS:
        t1 = time.time(); Forest.Kb = K < thr; forest = Forest(Xw, Yw, thr=thr, seed=0); dm = np.zeros(H * B); leaves = []
        for k, tree in enumerate(forest.trees):
            ids = np.asarray(forest._leaf(tree, xq)["leaf"], dtype=int); leaves.append(int(len(ids)))
            wts = np.ones(len(ids)) if len(ids) < 2 else lm.qrf_weights(Xw[ids], Yw[ids], xq, 10, 2, k)
            np.add.at(dm, ids, wts / wts.sum() / len(forest.trees))
        dms[thr] = dm
        dm_meta[str(thr)] = dict(leaf_pairs=leaves, distinct_scores_with_weight=int((dm > 0).sum()), seconds=round(time.time() - t1, 1))
        print(thr, dm_meta[str(thr)], file=log, flush=True)
    t_dm = time.time() - t0

    # --- per day back, each rule's weights normalised to sum to one over the days shown
    cols = dict(split=split, nexcp=by_day(nex), hopcpt=by_day(hop), distmatch=by_day(dms[0.1]), distmatch_thr05=by_day(dms[0.5]),
                ours=ours, ours_state=ours_state)
    tab = pd.DataFrame({"days_back": np.arange(1, H + 1), "bad": bad[i - np.arange(1, H + 1)].astype(int)})
    for k, v in cols.items():
        tab[k] = v / v.sum()
    tab.to_csv(os.path.join(OUT, "past_selected.csv"), index=False, float_format="%.8g")

    # --- the same weights per score (oldest first), kept so that questions about hours need no second run
    per_score = dict(split=np.ones(H * B), nexcp=nex, hopcpt=hop, distmatch=dms[0.1], distmatch_thr05=dms[0.5],
                     ours=np.repeat(ours[::-1], B), ours_state=np.repeat(ours_state[::-1], B))
    ps = pd.DataFrame({k: v / v.sum() for k, v in per_score.items()})
    ps.insert(0, "hour_of_day", np.arange(H * B) % B)                      # the target is hour 0 of its day
    ps.to_csv(os.path.join(OUT, "past_selected_scores.csv.gz"), index=False, float_format="%.6g")
    score_summary = {k: dict(effective_scores=float(1.0 / (ps[k] ** 2).sum()), scores_with_weight=int((ps[k] > 0).sum()),
                             share_same_hour_of_day=float(ps.loc[ps.hour_of_day == 0, k].sum()),
                             largest_single_score_share=float(ps[k].max())) for k in per_score}

    Kp = int((v_pool > 0).sum())                                           # the pooled certificate's window

    def summary(v):
        v = v / v.sum(); kb = np.arange(1, H + 1)
        return dict(days_with_weight=int((v > 0).sum()), effective_days=float(1.0 / (v ** 2).sum()),
                    share_last_28_days=float(v[:28].sum()), share_older_than_pooled_window=float(v[Kp:].sum()),
                    share_on_bad_days=float(v[tab.bad.to_numpy() == 1].sum()), mean_age_days=float((v * kb).sum()))

    meta = dict(column=col, day=i, days_of_scores=len(S), horizon_days=H, bad_days_in_horizon=int(tab.bad.sum()),
                pooled=dict(level=float(out_p[0]), mu=float(inp["mu_p"]), window_days=int((v_pool > 0).sum())),
                state=dict(level=float(out_s[0]), alpha=float(alpha_s), mu=float(mu_s), promise=float(1 - alpha_s),
                           days_with_weight=int((v_state > 0).sum())),
                hopcpt=dict(context="five forecaster features and the forecast", memory_scores=H * B,
                            training_queries=t - H * B, epochs=20, batch=256,
                            mse_retrieved=mse_fit, mse_equal_weights=mse_flat, seconds=round(t_hop, 1)),
                distmatch=dict(window=WIN, trees=len(forest.trees), ks_check_max_gap=ks_gap, seconds=round(t_dm, 1),
                               by_threshold=dm_meta),
                summary={k: summary(np.asarray(v, float)) for k, v in cols.items()}, per_score=score_summary)
    json.dump(meta, open(os.path.join(OUT, "past_selected.json"), "w"), indent=1)
    print(json.dumps(meta, indent=1))
