# (ICML 2027 submission) What Past Do We Need? Certifying Calibration-Conditional Coverage for Drifting Time Series

This repository contains the `whatpast` Python package, the source code for **"What Past Do We Need? Certifying
Calibration-Conditional Coverage for Drifting Time Series"**. It is self-contained (numpy, scipy and pandas only) and
reproduces the paper's certificates, lower bounds, baselines and experiments.

## Introduction

**Conformal prediction guarantees coverage on average over all the pasts a forecaster might have observed.** A forecaster
has one past, and when the data drifts, the threshold computed from it can under-cover with near certainty. Existing
methods for time series restore coverage on average over time, or estimate the size of the coverage error, but none
certifies, for the past actually observed, a level that the deployed threshold keeps.

<p align="center">
  <img src="./figures/fig_teaser.png" width="460"/>
  <br/>
  <em>Figure 1. An 80% average is not 80% in the quarter you are in. Split conformal covers 0.80 on average, but one
  quarter in six is below 0.75; the certified threshold, read at a raised level fixed in advance, is below 0.8 in 1.5% of
  quarters.</em>
</p>

**One identity organises the method.** A threshold is a quantile of past scores, and its coverage of the next period,
given the past, is

```
level  -  weighted mean displacement of the past  +  the next period's own displacement  -  noise
```

The past's displacement cannot be measured, but it enters only as a weighted mean, so a certificate needs a bound on that
mean: a **window**, which controls how much displacement and noise are taken on, and a **margin** by which the level is
raised to pay for both. The next period's displacement is one period's, not yet seen; what an observable state shows about
it can be stated or certified.

## Overall approach

<table align="center">
  <tr>
    <td><img src="./figures/fig_waterfill.png" height="190"/></td>
    <td><img src="./figures/fig_past.png" height="260"/></td>
  </tr>
  <tr>
    <td align="center"><b>(a) Water-filling</b>: periods whose cost is below the water level get weight (level - cost)</td>
    <td align="center"><b>(b) What past each rule uses</b> for one prediction on an electricity series</td>
  </tr>
</table>

**The weights are derived, not chosen.** Each past period k back has a cost c_k, a bound on how far its law at the
threshold lies from the target's. Water-filling gives it weight (mu - c_k)_+ at the smallest water level mu whose weights
pay for the noise, and reads the weighted quantile at level 1 - alpha + mu. Under drift Delta per period this is the
recent past, fading to zero after mu / Delta periods.

**No rule can certify with less.** A margin eps needs about alpha / eps^2 periods within cost eps (Theorem 3), so the
certifiable margin is of order (alpha Delta)^(1/3), even where nothing drifts; data alone never certifies pooling
(Theorem 4), and learning the drift rate costs a factor that cannot be removed (Theorem 6).

**Costs are stated or learned.** The stated-drift certificate takes four numbers from the user: a drift bound, the
dispersion of a period's misses (shared shocks), the gap between labels known in advance, and an allowance for the rest;
optionally the amplitude of a cycle such as the week. SD-WF and SD-WF+ learn the rate under steady drift.

## Main results

On **Run S** (168 electricity clients, 1,566 quarters, rule and checks fixed before any day was scored), the stated-drift
certificate at a median level of 0.889 is below 0.8 in **1.5%** of quarters; split conformal at level 0.8 in 50.6% (16.7%
below 0.75), and the same certificate stating a tenth of the drift in 11.9%. Online feedback holds a quarterly average more
cheaply (ACI aimed at 0.82: 0.3% of quarters, thresholds 1.11 times split conformal's, against the certificate's 1.35); what
the certificate adds is a level known in advance for the threshold in hand.

<p align="center">
  <img src="./figures/fig_condcov.png" width="460"/>
  <br/>
  <em>Figure 2 (the paper's Figure 5). Coverage of the next period given the past, where it can be computed exactly (500 simulated pasts per
  world). Marginal guarantees are below 0.9 in half or all of the pasts; water-filling with the true costs in at most 1%.</em>
</p>

## Install

```bash
pip install -e .            # or: uv pip install -e .
pip install -e ".[test]"    # with pytest
```

Python 3.10 or later; numpy, scipy and pandas.

## Quickstart

```python
import numpy as np
import whatpast as wp

days = [...]                                   # list of arrays: each day's 24 hourly absolute residuals, oldest first

# state the inputs from a burn-in that then carries no weight in the claim
labels = wp.plugins.previous_level_labels(days)
phi, gap = wp.plugins.stated_from_burn_in(days[:180], labels[:180], alpha=0.2)

rule = wp.StatedDrift(alpha=0.2, delta=0.1, drift=3e-4, dispersion=phi, label_gap=gap, allowance=0.05)
cert = rule.certify(days, labels=labels)       # certificate for the next day
cert.certified, cert.promise, cert.level, cert.window, cert.threshold
lo, hi = cert.interval(point_forecast)         # forecast -/+ threshold

df = wp.run_online(days, rule, start=180, labels=labels)   # day by day: certified, level, threshold, coverage
wp.summary(df, start=180, target=0.8)
```

`examples/quickstart.py` runs this on a simulated drifting series (about 2 seconds):

```
stated from the burn-in: dispersion 3.8, label gap 0.03
next day: certified True, promise 0.80, level 0.884 (water level 0.064, label term 0.016, allowance 0.004), window 214 days, threshold 1.897
certificate: certified on 100% of days, mean coverage 0.877, 0% of 5 quarters below 0.8
split conformal: mean coverage 0.776, 100% of 5 quarters below 0.8
Theorem 3: water-filling certifies margin 0.039; every valid rule over-covers by at least 0.008 with probability 1/2 - delta
```

## What is in the package

| Object | What it does | Paper |
|---|---|---|
| `WaterFilling(alpha, delta, costs)` | known costs per past period; weights (mu - c_k)_+, level 1 - alpha + mu | Theorem 1, Corollary 1(b) |
| `FixedWeights(alpha, delta, weights, costs)` | any weights fixed in advance (e.g. a window of K periods) at the margin of Theorem 1 | Theorem 1, Corollary 1(a) |
| `StatedDrift(alpha, delta, drift, dispersion, label_gap, allowance, cycle)` | the stated-drift certificate for periods of dependent scores | Section 3.4, Table 1 |
| `StateCertificate(...)`, `StateCertificate.plan(...)` | coverage given a state known in advance, level per state | Theorem 2, Definition 2 |
| `plan_water_level(...)` | a water level fixed in advance, for rules checked on realised weights | Section 3.4 |
| `SDWF`, `SDWFPlus`, `local_guard` | the drift rate learned under steady drift; the reversal guard | Theorem 5, Corollary "SD-WF+", Proposition "reversal guard" |
| `bounds` | V(eps), what past is needed, resolution, no adaptation, price of steadiness | Theorems 3, 4, 6; Corollary 3 |
| `core` | weighted quantile, noise constants, water level, the margin of Theorem 1, Corollary 1's window and tolerance | Section 3.2 |
| `plugins` | labels, the bad-day state, dispersion, label gap, cycle amplitude, stated offsets, per-state dispersion | Section 3.4, Appendix D |
| `baselines` | split conformal, window, PAC split, NexCP, ACI (per score and per period), Lepski window | Section 4 |
| `forecast` | the ridge forecaster of the paper's runs (daily absolute residuals) | Appendix D.1 |
| `online` | `run_online`, `quarters`, `summary` | Section 4.1 |
| `simulate` | the synthetic worlds and exact coverage given the past | Section 4.2 |

Every rule returns a `Certificate` with `certified`, `threshold`, `promise`, `level`, `margin`, `water_level`, `weights`
(per past period), `window`, `effective_scores`, `details` (the terms of the level and the checks), and the methods
`covers(scores)` and `interval(point_forecast)`.

## Reproduce experiments

The scripts in [`/scripts`](scripts) rebuild the paper's results with this package alone and compare them, day by day or
past by past, with the outputs stored in the paper's supplement.

```bash
# synthetic study: 5 worlds x 500 pasts x 10 rules
python scripts/reproduce_synthetic.py out/synthetic --stored <supplement>/results/synthetic_validity_raw.csv

# Run S: the stated-drift certificate on the UCI electricity clients
python scripts/reproduce_run_s.py electricity.txt.gz <supplement>/results/confirm4 out/run_s

# the account of the state's effect: pooled, stated offset and the certificate given the state
python scripts/reproduce_state_account.py electricity.txt.gz <supplement-additions>/results_revision/state_menu out/state_electricity
python scripts/reproduce_state_account.py traffic.txt.gz     <supplement-additions>/results_revision/traffic    out/state_traffic
python scripts/reproduce_state_account.py isone_hourly.csv.gz <supplement-additions>/results_revision/isone     out/state_isone
```

`scripts/reproduce.sh` runs all five. Data: `electricity.txt.gz` and `traffic.txt.gz` are the files of the LSTNet release
(github.com/laiguokun/multivariate-time-series-data); `isone_hourly.csv.gz` is the GEFCom2017 hourly demand of the eight
New England load zones (R package `gefcom2017data`), prepared by the supplement's preparation script.

What the scripts reproduce (one CPU; the files in [`scripts/expected`](scripts/expected) are their outputs):

| Experiment | Compared with the stored outputs | Result |
|---|---|---|
| Synthetic study (the paper's Figure 5 and Table 18) | 5 worlds x 500 pasts x 10 rules | all 25,000 values of coverage given the past identical (8 min) |
| Run S (Table 2, Figure 1) | 311 series, 273,991 days | certification agrees on every day; levels and coverage identical to the stored five decimals; stated dispersion and gap identical on all 311 series; 168 qualifying series, 1,566 quarters, 1.5% below 0.8, median level 0.889 (3 min) |
| State account, electricity (Table 3) | 311 series, 273,991 days, pooled / raised offset / given the state | every day agrees; levels and coverage identical to the stored six decimals (6 min) |
| State account, road traffic | 848 sensors, 437,568 days, three rules | every day agrees, values identical (7 min) |
| State account, New England | 8 zones, 39,680 days, three rules | every day agrees, values identical (2 min) |

Run L (the learned-drift run on the PJM regional series) is not rebuilt, because its raw data is not part of the supplement;
the test suite checks that `SDWFPlus` with dispersion, label allowance and guard returns the same thresholds as the code of
that run.

## Tests

```bash
pytest                                                    # unit tests and validity in simulation
WHATPAST_SUPPLEMENT=<supplement> WHATPAST_ADDITIONS=<supplement-additions> pytest   # plus equality with the paper's code
```

The second form also checks, on random inputs, that every rule, plug-in and baseline returns the same numbers as the
paper's experiment code.

## Keywords

Conformal Prediction, Time Series, Calibration-Conditional (PAC) Coverage, Distribution Shift, Drift, Water-Filling
