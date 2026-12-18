# Fifth run: the state's effect, ignored, stated or certified, on data no run has used

Written and hashed before any day of these data was scored. The hashes of this file, `revision_state_menu.py` and
`revision_traffic_checks.py` are recorded in `traffic_protocol.sha256`, with the time, before the run.

## What was looked at before

The file's shape (17,544 hours by 862 sensors), that it has no missing values, its range (0 to 0.724), and how many sensors
the exclusion rule below removes (14). No forecaster was fitted and no score, coverage or state was computed on these data.

## Data

Hourly road occupancy of 862 sensors of the California freeway system, 2015 to 2016, as released by Lai et al. (2018):
`traffic/traffic.txt.gz` of github.com/laiguokun/multivariate-time-series-data, the same release whose electricity file
reproduces Run S. Periods are days (b = 24).

## Everything fixed in advance

- **Exclusion.** A sensor is left out if more than 5% of its hourly values before the first evaluation day are zero
  (Run S's rule, `confirmation4.in_service`).
- **Scores.** Run S's forecaster, unchanged (`confirmation4.scores`): ridge on lags 1, 2, 24 and 168 hours and the previous
  hour's mean of the other sensors, refitted every day on the last 28 days; scores are absolute residuals.
- **State.** A day is bad if more than 20% of the previous day's scores exceeded the 0.88-quantile of the 28 days before.
- **Rules.** `revision_state_menu.py` exactly as hashed, at delta = 0.1, with Run S's stated drift Delta = 3e-4 per day and
  allowance varsigma = 0.05, carried over from electricity without change. Each sensor's first 180 scored days state every
  input (dispersion for the pooled law and for each state, each state's share, a level per state, the cycle amplitude, the
  offset per state) and then carry no weight. Every rule pays the weekly cycle in its level (stated amplitude times the
  realised imbalance of its weights over the week). The four rules:
  - `pooled`: weights by age, promise 0.8; it ignores the state's effect.
  - `offset_lo`: the pooled threshold, promise 0.8 - c0(s); it states the effect.
  - `offset_hi`: the pooled certificate at level 0.8 + c0(s), promise 0.8; it states the effect.
  - `state`: Theorem 2, a promise per state; it certifies the effect.
- **Unit of evaluation.** For each sensor, rule and state: the mean coverage over that state's certified days, if there are
  at least 20 (a day has only 24 scores). A sensor *qualifies* for a rule with at least 90 certified days.
  *Significantly below* means more than two standard errors below the promise (standard error from the days' spread).

## Checks (each passes or fails as stated)

- **T1.** Under `state`, among qualifying sensors, at most 5% are significantly below their promise after good days.
- **T2.** Under `state`, the same after bad days.
- **T3.** Under `offset_lo`, the same after bad days.

## Predictions

- **P1 (ignoring the state fails given the state).** Under `pooled`, the share of qualifying sensors whose mean coverage after
  bad days is below 0.8 exceeds the share after good days by at least 10 percentage points.
- **P2 (certifying costs days).** `state` certifies a smaller share of bad days than `offset_lo` on the sensors where both
  qualify.
- **P3 (the state is not sufficient).** Under `state`, pooled over qualifying sensors, coverage less the promise is lower on
  the first good day after a bad one than 8 to 30 days after one.

## What will be reported whatever happens

Every check and prediction, met or not, the numbers behind each, the number of sensors scored, excluded and qualifying
per rule, and every deviation from this protocol, if any.
