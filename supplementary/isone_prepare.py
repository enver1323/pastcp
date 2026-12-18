"""Sixth run, step 0: the hourly demand of the eight bottom-level zones of ISO New England (GEFCom2017, R package
gefcom2017data, data/gefcom.rda) as an hourly matrix in the layout the rule file reads (rows: hours, columns: zones, no
header). Hours are placed by (date, hour of day 1..24); an hour with no record (the clock change in spring) is filled by
linear interpolation in time within the zone; a duplicated hour is averaged. No forecaster, score or coverage is computed.
Usage: python isone_prepare.py GEFCOM_RDA OUT_CSV_GZ
"""
import sys

import numpy as np
import pandas as pd
import pyreadr

ZONES = ["CT", "ME", "NEMASSBOST", "NH", "RI", "SEMASS", "VT", "WCMASS"]      # the eight bottom-level zones, alphabetical
d = pyreadr.read_r(sys.argv[1])["gefcom"]
d = d[d["zone"].isin(ZONES)].copy()
d["date"] = pd.to_datetime(d["date"])
start = d["date"].min()
days = int((d["date"].max() - start).days) + 1
pos = ((d["date"] - start).dt.days * 24 + (d["hour"].astype(int) - 1)).to_numpy()
A = np.full((days * 24, len(ZONES)), np.nan)
for j, z in enumerate(ZONES):
    m = (d["zone"] == z).to_numpy()
    s = pd.Series(d.loc[m, "demand"].to_numpy(float), index=pos[m]).groupby(level=0).mean()
    A[s.index.to_numpy(), j] = s.to_numpy()
missing = int(np.isnan(A).sum())
A = pd.DataFrame(A).interpolate(method="linear", limit_direction="both").to_numpy()
pd.DataFrame(A).to_csv(sys.argv[2], header=False, index=False, float_format="%.1f")
print(f"zones {len(ZONES)}, days {days}, hours {len(A)}, hours filled by interpolation {missing} "
      f"({missing // len(ZONES)} per zone), zeros {int((A == 0).sum())}, first day {start.date()}")
