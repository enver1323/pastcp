"""The forecaster of the paper's runs, to turn an hourly series into daily periods of absolute residuals."""
from __future__ import annotations

import numpy as np


def ridge_daily_scores(y, X, period_length: int, n_periods: int, train_periods: int = 28, lam: float = 1.0) -> list[np.ndarray]:
    """Absolute residuals of a ridge regression refitted every period on the last `train_periods` periods (standardised
    features, intercept by centring). Returns one array of period_length scores per period, from period train_periods on."""
    y = np.asarray(y, float)
    X = np.asarray(X, float)
    b = period_length
    S = []
    for d in range(train_periods, n_periods):
        tr = slice((d - train_periods) * b, d * b)
        te = slice(d * b, (d + 1) * b)
        mu = X[tr].mean(0)
        sd = X[tr].std(0) + 1e-8
        Z = (X[tr] - mu) / sd
        w = np.linalg.solve(Z.T @ Z + lam * np.eye(Z.shape[1]), Z.T @ (y[tr] - y[tr].mean()))
        S.append(np.abs(y[te] - (((X[te] - mu) / sd) @ w + y[tr].mean())))
    return S


def lagged_features(y, lags=(1, 2, 24, 168), exogenous=None) -> np.ndarray:
    """Columns y lagged by each lag (circular shift; drop the first max(lags) rows before use) and optional exogenous columns."""
    y = np.asarray(y, float)
    cols = [np.roll(y, k) for k in lags]
    if exogenous is not None:
        ex = np.asarray(exogenous, float)
        cols += [ex] if ex.ndim == 1 else list(ex.T)
    return np.column_stack(cols)


def column_scores(matrix, column: int, period_length: int = 24, start: int = 168, total=None) -> list[np.ndarray]:
    """The paper's forecaster for one column of an hourly matrix (e.g. the UCI electricity or the road-traffic file):
    ridge on the column at lags 1, 2, 24 and 168 hours and the previous hour's mean of the other columns, refitted every
    day on the last 28 days."""
    A = np.asarray(matrix, float)
    total = A.sum(1) if total is None else np.asarray(total, float)
    y = A[:, column].copy()
    others = np.roll((total - y) / (A.shape[1] - 1), 1)
    X = lagged_features(y, (1, 2, 24, 168), others)
    n = (len(y) - start) // period_length
    return ridge_daily_scores(y[start:start + n * period_length], X[start:start + n * period_length], period_length, n)
