"""Running a rule period by period over a series, and the summaries the paper reports."""
from __future__ import annotations

import inspect
from typing import Sequence

import numpy as np
import pandas as pd

from . import core


def run_online(periods, rule, start: int, past_from: int = 0, labels: Sequence | None = None, states: Sequence | None = None,
               places: Sequence | None = None, stop: int | None = None) -> pd.DataFrame:
    """Certify each period t in [start, stop) from periods past_from..t-1 and score it on period t.

    labels, states, places: one entry per period of the whole series (they are sliced to the past; a StateCertificate also
    gets states[t] as the target's state). Places default to the period index modulo 7 when the rule pays a cycle.
    Returns one row per period: certified, promise, level, threshold, coverage (share of period t's scores covered),
    window, water level, effective scores.
    """
    P = core.as_periods(periods)
    n = len(P) if stop is None else stop
    params = inspect.signature(rule.certify).parameters
    if places is None and getattr(rule, "cycle", 0) > 0:
        places = np.arange(len(P)) % getattr(rule, "cycle_length", 7)
    rows = []
    for t in range(start, n):
        past = P[past_from:t]
        kw = {}
        if "labels" in params and labels is not None:
            kw["labels"] = np.asarray(labels)[past_from:t]
        if "places" in params and places is not None:
            kw["places"] = np.asarray(places)[past_from:t]
        if "states" in params and states is not None:
            kw["states"] = np.asarray(states)[past_from:t]
            kw["target_state"] = states[t].item() if hasattr(states[t], "item") else states[t]
        c = rule.certify(past, **kw)
        rows.append(dict(period=t, certified=c.certified, promise=c.promise, level=c.level, threshold=c.threshold,
                         coverage=c.covers(P[t]) if c.certified else np.nan, window=c.window, water_level=c.water_level,
                         effective_scores=c.effective_scores))
    return pd.DataFrame(rows)


def quarters(df: pd.DataFrame, start: int, length: int = 90, min_periods: int = 45, coverage: str = "coverage") -> pd.DataFrame:
    """Mean coverage over the certified periods of consecutive blocks of `length` periods from `start` (blocks with fewer
    than min_periods certified periods are dropped), as in the paper's quarters."""
    d = df[df["certified"]] if "certified" in df else df
    q = (d["period"] - start) // length
    g = d.groupby(q).agg(n=("period", "size"), coverage=(coverage, "mean"))
    return g[g["n"] >= min_periods].rename_axis("quarter").reset_index()


def summary(df: pd.DataFrame, start: int, target: float, length: int = 90, min_periods: int = 45) -> dict:
    """Share of periods certified, mean coverage on them, median level, and the share of quarters below the target."""
    c = df[df["certified"]]
    q = quarters(df, start, length, min_periods)
    return dict(periods=len(df), certified=float(df["certified"].mean()), coverage=float(c["coverage"].mean()) if len(c) else np.nan,
                level=float(c["level"].median()) if len(c) else np.nan, quarters=len(q),
                quarters_below=float((q["coverage"] < target).mean()) if len(q) else np.nan)
