# Response to the third review

We thank the reviewer for recomputing our audit from the per-day files. Their within-month reading turned out to be the
key to this round. Concerns 1 and 2 have a single root, and the revision addresses that root rather than each symptom.

Theorem numbers below are those of the revised PDF: the new certificate given a state is Theorem 2, so the converse is
now Theorem 3, and so on. Everything computed for this round is labelled "computed after the runs" and is post hoc on
series already scored.

---

## The root of concerns 1 and 2

**A certificate covers the law given whatever it conditions on.** Run S conditioned on a label about yesterday's *mean*
score. The audit, like any user, conditions on yesterday's *tail*. The "unpaid term" is that mismatch, not a failure of
the certificate. Paying for it with a constant c₀ is the wrong remedy, as the reviewer saw: a constant must cover the
worst state. The right remedy is to put the state into the reference.

**New Theorem 2 (certificate given a state).**
- Each past period gets water-filling weight only if it was in the same observable state as the target. A day is
  certified when the realised same-state weights meet Corollary 1(b)'s condition V ≥ κ²(μ_s), with the water level μ_s
  fixed in advance; the rule abstains otherwise.
- The weights are chosen from what was known before each period, so the martingale argument of Theorem 1 keeps its
  form. Fixing μ_s lets one exponential bound serve every realised set of same-state periods.
- The proof is half a page (Appendix A). With λ = 1/(a + c/3), the Bernstein factor collapses to λ/(2a), and V ≥ κ²(μ)
  is exactly what is needed.
- With one state it is Corollary 1(b); with scores as observations and costs between regimes, it is Theorem 8.
- **It states its price:** a state seen in a share π of periods has π of the weight, so its margin is about π^(−1/3)
  times larger. In a rare state the rule abstains.

**We ran it on Run S's own series.** The public release of the 321-client electricity file reproduces Run S's stored
daily coverage to rounding (3×10⁻⁶). Post hoc, with every input of Run S except the label (Table 16):

| | Run S (label on the mean) | Given the state (previous day's tail) |
|---|---|---|
| series that qualify | 168 | **289** |
| days certified after a good / bad day | 93% / 93% | 67% / **0%** |
| coverage given the past after a good day | 0.896 | 0.894 |
| coverage given the past after a bad day | 0.840 | — (abstains) |
| days after a day it covered below 0.8 | 19% | **5%** |
| drop after such a day, within 30 days | 0.043 | **0.024** |
| quarters below 0.8 | 1.4% | 1.1% |
| median level after a good day | 0.888 | 0.878 |

- **It certifies more series, at a lower level.** Dropping the mean label also drops its gap cost, so the rule pays its
  own way in the common state.
- **It stops promising where the promise used to sag.** After a bad day the state's own past is too thin to pay for
  level 0.8; that is the π^(−1/3) price at π ≈ 0.2, so the rule abstains rather than promise.

## Concern 2: the time scale of the drop

You were right, and the revision now builds on your reading.
- **Two parts.** Of the pooled drop of 0.079, 0.043 survives within 30 days of one series. The drop also fades fast:
  coverage is 0.821, 0.871, 0.882 and 0.887 at 1, 2, 3 and 4–7 days after a day below 0.8, then 0.916 and 0.933 later.
- **What each part is.** About half is persistence the next day inherits: the target's own displacement, which
  Theorem 2 conditions on. The rest moves over months. It is a long-window threshold lagging the season: in identity (1),
  the past's displacement exceeding the stated drift at short lags, which Table 1 already audits.
- **The residue under Theorem 2 is slow.** On the 5% of its certified days that follow a day it covered below 0.8,
  coverage is 0.813, and below 0.8 on 35 of 128 series. Within a month that drop is 0.024. A drift stated from the
  series' own profile, or a shorter window (Corollary 1(d)), would pay it.
- **E.5's claim that the displacement "varies between series"** is softened: differences in the series' overall levels
  explain the same pattern.

## Concern 1: coverage given the past is never certified

Coverage given *everything* still cannot be certified without an assumption on the step not yet seen; that is Theorem 5,
and the paper's thesis. What can be certified, and now is, is coverage given any observable state the user chooses. The
residue beyond the state is audited without bias.

**Your question 1, answered:** a constant c₀ from each burn-in is a median 0.07 (0.03–0.13) and leaves 12 of the 168
series certified. The paper now says this in Section 8 and uses it to motivate Theorem 2.

## Concern 3: the evidence does not test the claim's probability

This remains a limitation, stated in Section 9. δ is measured on resampled pasts; the pre-specified checks test means,
and item 2 now explains why a mean sees displacement and not noise.

## Concern 4: two statements needed tightening

- **Theorem 1(ii)** now reads "whenever q̂_w ≥ u⋆, which includes every past in B_w outside that event". The constant
  c₀ is required almost surely.
- **Proposition 4:** the body says the factor φ/b "cannot be improved in general, though the bound binds at worlds whose
  periods repeat draws exactly, not at every world with that dispersion". The appendix adds that a rule can see the
  repeats, and that a shared-shock bound at ordinary worlds is not proved.

## Smaller points

| Point | Change |
|---|---|
| Abstract rate omits φ/b | Now (a/Δ²)^(1/3) periods and (aΔ)^(1/3) margin, with a = αφ/b |
| E.5 "varies between series" | Softened, as above |
| Section 6 "nothing below depends" on days | "The method does not depend on these choices; the numbers do" |
| E.5 "a design for a further run" | Replaced by the certificate given a state, run on these series |

## Your other questions

2. **Does a label on the tail remove the within-month drop?** Conditioning on the tail, as Theorem 2 does, nearly halves
   it, from 0.043 to 0.024. What remains is slow.
3. **An empirical-variance bound instead of a stated φ?** It would make φ adaptive within the certificate. We have not
   proved it, and the paper keeps φ stated and audited.

## Density (concern 5)

The body was tightened to make room for Theorem 2 within 8 pages: Section 5's cost paragraph, Section 6's menu and parts
of Section 8. We agree the paper is dense.

## What remains a limitation

Coverage given everything known is certified only as far as the chosen state carries it. The stated bounds are audited,
not verified. The margin is 1.5 times what resampled pasts need. All real evidence is on electricity load, and the
state-conditional run is post hoc on series already scored.
