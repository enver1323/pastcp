"""Formats the results of past_selected.py over series as the paper's table (Appendix E.1): per rule, the median and range
over series of the effective number of scores and of the share of weight on days older than the pooled certificate's window.
Usage: python past_selected_table.py results_revision   (reads past_selected/ and past_selected_series/k*/; writes
       past_selected_series/summary_by_series.csv and past_selected_series/tab_past_series_body.tex)"""
import glob
import json
import os
import sys

import pandas as pd

RR = sys.argv[1]
rows = []
for f in [os.path.join(RR, "past_selected", "past_selected.json")] + sorted(glob.glob(os.path.join(RR, "past_selected_series", "k*", "past_selected.json"))):
    m = json.load(open(f))
    for k, v in m["per_score"].items():
        rows.append(dict(series=m["column"], day=m["day"], days_shown=m["horizon_days"], pooled_window=m["pooled"]["window_days"], rule=k,
                         effective_scores=v["effective_scores"], share_older_than_window=m["summary"][k]["share_older_than_pooled_window"]))
S = pd.DataFrame(rows); S.to_csv(os.path.join(RR, "past_selected_series", "summary_by_series.csv"), index=False)
names = [("split", "Split conformal"), ("nexcp", "NexCP"), ("hopcpt", "HopCPT (re-implemented)"), ("distmatch", "DistMatch (re-implemented), threshold $0.1$"),
         ("ours", "Ours (Corollary~\\ref{cor:window})"), ("ours_state", "Ours, given the state (Theorem~\\ref{thm:state})"),
         ("distmatch_thr05", "DistMatch, threshold $0.5$")]
with open(os.path.join(RR, "past_selected_series", "tab_past_series_body.tex"), "w") as fh:
    for key, name in names:
        g = S[S.rule == key]; e, o = g.effective_scores, 100 * g.share_older_than_window
        if key == "distmatch_thr05":
            fh.write("\\midrule\n")
        nums = f"{e.median():,.0f}; {e.min():,.0f}--{e.max():,.0f}".replace(",", "{,}")
        fh.write(f"{name} & {nums} & {o.median():.0f}\\%; {o.min():.0f}--{o.max():.0f}\\%\\\\\n")
print("series:", S.series.nunique(), sorted(S.series.unique().tolist()), "| days shown:", sorted(S.days_shown.unique().tolist()),
      "| pooled windows:", sorted(S.pooled_window.unique().tolist()))
print(open(os.path.join(RR, "past_selected_series", "tab_past_series_body.tex")).read())
