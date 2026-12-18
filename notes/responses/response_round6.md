# Response to the sixth review

We thank the reviewer for the checks run against our files. Concerns 1 to 3 said that our evidence was counted in a way that could not support the claims, and they were right. We begin with the root of that problem, because the fix is one change and not three.

## The core problem, and the fix

We were counting **series on the wrong side of a promise**. That statistic has two faults.

- **It mixes two things.** A series' margin over its promise is the certificate's unspent slack minus the state's effect. The slack has nothing to do with the state. A count on one side of a line therefore could neither show a promise broken (the slack hid the effect) nor tell a kept promise from a broken one (the reviewer's concern 1).
- **Its standard errors took a series' days as independent** (concern 2).

The paper's own identity says what to measure instead: its terms. So the unit of evidence is now the **state's effect**, measured directly as a paired contrast within each series. On the pooled threshold, it is a series' mean coverage over all certified days less its mean coverage over certified bad days. The slack is common to both means and cancels. Everything else is read against it:

- what each rule **sets aside** for the effect (nothing, a stated offset, or the state's own past);
- the **unpaid part** of a stated offset (effect less offset);
- each rule's **margin** per state, and **parity**: the margin after bad days less half the margin after good days. A rule that treats the state keeps at least half its protection after a bad day; a rule that spends its margin on the state's effect does not.

All intervals are 95% and come from a bootstrap that resamples 28-day calendar blocks jointly for all series, which keeps the dependence within a series and between series on the same days, and also resamples series. Section and table numbers below refer to the revised PDF.

## 1 and 3. Checks that cannot fail, and a bar within reach of noise

Agreed on both. We did three things.

- **We say so in the paper** (Section 8 item 6, Appendix E.7). The fifth run's checks were met but could not have failed: by the same count the rule that ignores the state has 38 of 848 sensors (4.5%) below after bad days and would have passed the 5% bar. We report the run as it was fixed and no longer lean on those checks.
- **We re-read traffic through the account** (Table 16). The rules and data were fixed in advance; the analysis is post hoc and labelled so.
- **We fixed checks that can fail and ran them on data no run had used**: the eight load zones of ISO New England over 14 years (GEFCom2017). A check asks that the *lower end* of an interval be above its bar, so noise alone cannot meet it. The first prediction is that the ignoring rule *fails* the parity check the others must pass. The protocol, code and prepared data were hashed before scoring (Appendix E.8, Tables 25 and 26).

**The sixth run: five of seven met.**

| | quantity | result | |
|---|---|---|---|
| C1 | state's effect, lower end above 0.02 | 0.054 (0.046, 0.062) | met |
| C2 | stated offset, lower promise: margins and parity above 0 | +0.167 after bad days; parity +0.129 | met |
| C3 | stated offset, raised level: the same | +0.114 after bad days (one zone enters) | met |
| C4 | certified (Theorem 2): the same | no bad day certified in any zone | **not met** |
| P1 | ignoring fails parity, upper end below 0 | −0.024 (−0.034, −0.015) | met |
| P2 | the stated offset covers the effect | unpaid −0.099 (−0.106, −0.091) | met |
| P3 | the one-day state captures most of what refinements show | 0.007 against 0.054 after good days; nothing to compare after bad days | **not met** |

Two things about this run should be said plainly.

- **A check failed, and we report it.** Theorem 2 could promise nothing after a bad day in any zone: with bad days 13–15% of days and high dispersion on them, the state's own past pays for no level down to 0.6. P3 then lacked a number for bad days. Our script skipped the missing number and printed "met"; by the protocol's own rule (a quantity that cannot be computed is not met) we count it as not met.
- **There was one deviation.** The first launch scored the zones and then stopped with an error before any result was printed: the account script could not take percentiles of an empty list. We added three guards, kept the hashed original and the diff in the supplement, verified that the electricity and traffic accounts are reproduced exactly, and re-ran.

## 2. "Fails on 82 of 293 series (13 significantly)"

Withdrawn. The paper now says what the data supports (Table 16; Section 8 item 5).

| after a bad day | electricity (294 series) | traffic (451) | New England (8 zones) |
|---|---|---|---|
| state's effect | 0.055 (0.045, 0.065) | 0.041 (0.034, 0.047) | 0.054 (0.046, 0.062) |
| series with a positive effect | 100% | 99% | 100% |
| ignore: margin at a promise of 0.8 | +0.010 (−0.009, +0.029) | +0.024 (0.015, 0.035) | +0.015 (0.005, 0.024) |
| ignore: margin after good days | +0.079 | +0.076 | +0.078 |
| ignore: parity | −0.030 (−0.045, −0.013) | −0.014 (−0.022, −0.005) | −0.024 (−0.034, −0.015) |
| ignore: series truly below (model) | 27% (16–35) | 11% (3–18) | too few series |
| stated offset: unpaid part | −0.023 (−0.034, −0.012) | −0.016 (−0.024, −0.009) | −0.099 (−0.106, −0.091) |
| stated, lower promise: margin | +0.088 | +0.081 | +0.167 |
| certified: bad days certified, margin | 19%, +0.145 | 9%, +0.155 | 0% |

- **The solid finding is the one the reviewer named:** the drop in margin, now measured as the state's effect, about 0.05 on three data sets and present on essentially every series.
- **Ignoring it keeps the promise on average, by slack.** The pooled margin (0.064) is budgeted for drift and noise, which left it unspent on this data. In a past that spends it, which the certificate permits, coverage after a bad day is 0.8 − 0.055. The simulation shows exactly this (Table 17).
- **The share truly below is model-based and labelled so.** True margins are taken as normal across series, with their variance from the covariance of two calendar halves, whose noise is independent. Our estimate on electricity (27%) agrees with the reviewer's (22–30%). On traffic ours is lower (11% against 17–24%), because our table uses the 451 sensors on which all four rules qualify and the reviewer's used all 848. We do not name individual series: one series' interval is as wide as the mean margin.

## 4. The motivating figure

Replaced with real data (Figure 1). Over the 1,566 quarters of Run S's electricity series, split conformal at level 0.8 covers 0.80 on average, yet half of the quarters fall short and one in six is below 0.75; the certified threshold falls short in 1.5%. The caption says that the certificate's intervals are wider. The simulation, where coverage given the past is exact, remains as Figure 2.

## 5. "Stating wins" rested on a violated assumption

Agreed. The claim is replaced by a measured one, with the sensitivity analysis requested (Table 19).

| safety factor | unpaid part, electricity | unpaid part, traffic | series whose later effect exceeds the offset |
|---|---|---|---|
| 0.5 | +0.021 (0.010, 0.031) | +0.015 (0.008, 0.022) | 83%, 77% |
| 1.0 | −0.009 (−0.019, +0.002) | −0.005 (−0.013, +0.001) | 42%, 43% |
| 1.25 (as run) | −0.023 (−0.034, −0.012) | −0.016 (−0.024, −0.009) | 31%, 35% |
| 1.5 | −0.038 (−0.050, −0.027) | −0.026 (−0.035, −0.019) | 21%, 28% |

- **The offset covers the effect on average only from a factor of about 1.** At 1.25 it does, on all three data sets.
- **The realised margin is not the evidence.** From a factor of 0.5 up, the margin after bad days stays positive and 1–4% of series are truly below (model), because the certificate's unspent margin absorbs an offset that is too small. The paper now calls this slack and says it is no guarantee.
- **A stated offset can be wrong in either direction.** It is exceeded on a third of series; on New England, six months of burn-in overstated it threefold (0.153 against 0.054), so the promise after bad days was 0.63 where about 0.75 would have held.
- **The paper's conclusion is now modest:** stating is the practical route; certifying was affordable on 19%, 9% and 0% of bad days; Theorem 2 is the safeguard where the effect may move and the state is common.

## 6. Sufficiency, quantified

Corollary 2 is restated so that data can estimate what it needs (Section 3, Definition 2; proof in Appendix A).

- **Definition.** The *shortfall* of a state relative to a refinement is how much less the threshold covers in the worst cell of the refinement.
- **Corollary.** Under Theorem 2, coverage given any refinement is at least the promise less that shortfall, with the same probability. The earlier (ε, η) statement for the whole past is kept as its limit.
- **A unification we had missed.** The state's effect is the shortfall of *no state* relative to the one-day state, and Theorem 1(ii) is the corollary at that step. The three choices (ignore, state, certify) recur at every refinement.

A shortfall is a difference of two mean coverages, so it has an estimate and an interval (Table 18):

| state | refined by | electricity | traffic | New England |
|---|---|---|---|---|
| none | the previous day was bad | 0.056 (0.047, 0.065) | 0.042 (0.036, 0.048) | 0.054 (0.046, 0.062) |
| one-day, after a good day | days since the last bad day | 0.015 (0.011, 0.019) | 0.017 (0.015, 0.020) | 0.007 (0.004, 0.012) |
| one-day, after a bad day | a run of bad days | 0.019 (0.013, 0.025) | 0.002 (0.000, 0.012) | not certified |
| one-day, after a good day | the weekday | 0.014 (0.010, 0.019) | 0.056 (0.044, 0.069) | 0.048 (0.041, 0.055) |

The one-day state removes most of what recent bad days show. The weekday is a second omitted feature, as large as the state's effect on traffic and New England. The certificates claim coverage of a day drawn from the week, so they ignore it by design; the paper now says so with a number, and lists it as a limitation.

## Smaller points

- **Abstract.** It now says "no rule can certify with a smaller margin, up to constants", and that the certified thresholds "keep the levels they promise, which are lower after a badly covered day".
- **Figure 2.** A failure share is bold only when it exceeds δ beyond the noise of 500 pasts; PAC split's 11% under no drift is no longer bold.
- **Pre-specification.** The paper says in three places that the records are our own, held by no third party, and that the traffic rule file was last changed four minutes before it was hashed.
- **Length.** The appendix opens with a one-page map of where each result is and what it supports.

## Answers to the questions

1. **Do the conclusions of the two tables hold with dependence-aware standard errors?** The state's effect and the margins do, with the intervals above. The counts of series "below" and "significantly below" did not, and are withdrawn.
2. **What share of series is truly below its promise, with an interval?** After bad days (model-based): ignoring, 27% (16–35) on electricity and 11% (3–18) on traffic; stated offset, 2% (0–5) and 2% (1–4); certified, 0%.
3. **How does the stated offset behave at factors 1.0 and 1.5?** At 1.0 it just covers the effect on average (unpaid −0.009 and −0.005, intervals touching zero); at 1.5 it covers it with room (−0.038 and −0.026). The full range from 0 to 2 is in Table 19.
