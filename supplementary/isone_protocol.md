# Sixth run: checks that can fail, on data no run has used

Written and hashed before any day of this data was scored. `isone_protocol.sha256` records the time and the hashes of this
file, the preparation script, the rule file, the account script, the checks script and the prepared data file.
The record is our own: no third party holds it.

## Why this run

The fifth run's checks (traffic) counted sensors "significantly below" their promise. A review pointed out that the rule
which ignores the state would have passed the same checks, so they could not tell a kept promise from a broken one. This run
fixes its checks on quantities that can: the state's effect measured as a paired contrast, each rule's margin with an
interval that allows for dependence, and a parity check that the ignoring rule is predicted to fail.

## What was known and looked at before

- The results of the same analysis on electricity and traffic (post hoc there) were known when this was written: the state's
  effect 0.055 and 0.041; parity of the ignoring rule -0.030 and -0.014; the stated offset's unpaid part -0.023 and -0.016.
- Of this data: its shape (10 zones, 124,171 hourly records each, 1 March 2003 to 30 April 2017), that no demand is missing
  or zero, and that 29 days per zone have 23 records. No forecaster was fitted and no score, coverage or state was computed.

## Data

Hourly electricity demand of ISO New England by zone, as used in GEFCom2017: `data/gefcom.rda` of
github.com/camroach87/gefcom2017data. The eight bottom-level zones are used (CT, ME, NEMASSBOST, NH, RI, SEMASS, VT, WCMASS);
the two aggregates (MASS, TOTAL) are sums of these and are left out. `isone_prepare.py` lays the hours out by date and hour
of day; an hour with no record is filled by linear interpolation in time. Periods are days (b = 24). Earlier runs used PJM
regional series, UCI client series and California traffic; none used this data.

## Everything fixed in advance

- **Scores, state, rules:** exactly the fifth run's. Run S's forecaster; a day is bad if more than 20% of the previous day's
  scores exceeded the 0.88-quantile of the 28 days before; `revision_state_menu.py` with the same hash as in the fifth run,
  so every constant is unchanged (delta = 0.1, Delta = 3e-4 per day, varsigma = 0.05, inputs stated from each zone's first
  180 scored days, which then carry no weight). Four rules: `pooled` ignores the state's effect; `offset_lo` and `offset_hi`
  state it; `state` certifies it (Theorem 2).
- **Analysis:** `revision_state_account.py MENU OUT --calendar-only`, as hashed. Zones are those where all four rules have at
  least 90 certified days; a zone enters a state's mean with at least 20 certified days in that state.
  - *State's effect* of a bad day: on the pooled threshold, a zone's mean coverage over all certified days less its mean
    coverage over certified bad days; the mean over zones.
  - *Margin*: a zone's mean coverage less its promise over a state's certified days; the mean over zones.
  - *Parity*: margin after bad days less half the margin after good days.
  - *Unpaid part* of the stated offset: the state's effect less the offset stated for bad days.
  - *Shortfall* of a state relative to a refinement: the state's mean margin less the mean margin in the worst cell.
  - *Intervals*: 95% percentile bootstrap, 2,000 draws, resampling 28-day calendar blocks jointly for all zones (with eight
    zones, zones are not resampled).

## Checks (each is met or not met as stated; one that cannot be computed is not met)

- **C1. The state matters.** The lower end of the interval of the state's effect is above 0.02.
- **C2. Stated, lower promise.** The lower ends of the intervals of its margin after good days, its margin after bad days and
  its parity are above 0.
- **C3. Stated, raised level.** The same three for `offset_hi`.
- **C4. Certified.** The same three for `state`.

## Predictions

- **P1. Ignoring fails the check the others pass.** The upper end of the interval of the pooled rule's parity is below 0.
- **P2. The stated offset covers the effect on average.** The upper end of the interval of the unpaid part is below 0.
  (Thirteen years follow a six-month burn-in; if the state's effect moved, this fails.)
- **P3. The one-day state captures most of what its refinements show.** Its largest shortfall relative to the days since the
  last bad day (after good days) or to a run of bad days (after bad days) is less than half the shortfall of no state relative
  to the previous day's state.

## What will be reported whatever happens

Every check and prediction, met or not, with its numbers; each zone's state's effect and margins; the number of zones scored
and qualifying; and every deviation from this protocol, if any.
