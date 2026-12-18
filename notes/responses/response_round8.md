# Response to the eighth review

The review accepted the paper at the lower edge, on two conditions: correct the abstract's last sentence, and put a
number on the comparison with online feedback (ACI). It also said that the evidence against feedback was weak where the
paper showed it and stronger where the paper did not look.

We read these as one problem. The real-data section judged every rule by one yardstick, the average of a quarter, and
that is the yardstick feedback is built to control. A rule with a margin beats centred rules on it by construction, and
an online rule with a small margin beats the certificate on it at less cost. The certificate's claim is a different one:
a level known before the period, for the threshold in hand. The revision therefore orders the evidence by **what each
kind of rule controls**, and reports each on the yardstick that fits it:

| What is controlled | Who controls it | Evidence |
|---|---|---|
| the average over time | feedback, cheaply | ACI aimed at 0.82: 0.3% of quarters below 0.8, thresholds 1.11 times split conformal's. Certificate: 1.5%, at 1.35 times |
| the day in hand, given what is known before it | nobody without paying for the state | after a badly covered day ACI covers 0.77 to 0.78 against its target 0.8, on three data sets |
| a law that moves faster than feedback repays | a certificate with stated costs | simulated: under an oscillating mean ACI is below 0.9 in every past |

All new numbers come from one new script in the supplement, `revision_feedback.py`, which was run twice end to end with
identical output.

## 1. The abstract's last sentence

**Before.** "…the certified thresholds keep the levels they promise, whereas rules aimed at the nominal level, online
ones included, fall below it about as often as not." The review is right on both counts: the contrast holds for any
rule with a margin against any rule without one, and it is untrue of NexCP (11.3%).

**Now.** "…the certified thresholds kept a level announced before the data was seen; online feedback holds the average
over time at a smaller margin, but covers below its target on the days after a badly covered one, the part that a
stated offset pays for."

This states the practical claim as the review suggested (a level known in advance), drops the comparison with centred
rules, and concedes the average over time to feedback. Contribution (3) and the Limitations say the same.

## 2. The comparison with ACI, in numbers

Section 4.1's paragraph is now "What feedback controls, and at what price", with a new table in Appendix D.6. On Run S
(168 series, 1,566 quarters), day-ahead ACI at raised targets, beside the certificate:

| rule | level | quarters below 0.8 | lowest quarter | s.d. of quarters | threshold / split conformal's |
|---|---|---|---|---|---|
| Certificate | 0.889 | 1.5% | 0.52 | 0.035 | 1.35 |
| ACI | 0.80 | 50.6% | 0.77 | 0.008 | 1.04 |
| ACI | 0.81 | 6.3% | 0.78 | 0.008 | 1.08 |
| ACI | 0.82 | 0.3% | 0.79 | 0.007 | 1.11 |
| ACI | 0.83 | 0.1% | 0.80 | 0.007 | 1.15 |
| ACI | 0.85 | 0% | 0.82 | 0.007 | 1.22 |

These reproduce the reviewer's figures. The paper says in the body: "For that purpose feedback is the better tool."
Table 2 has a row "ACI, aimed at 0.82" in place of the row for the other arm's weights.

Two qualifications are stated, neither as a rebuttal. The margin 0.02 was found by scanning targets on these same
quarters, where the certificate's level follows from bounds stated before them; whether a margin fixed on a burn-in
would do as well was not tested, and the appendix says so.

## 3. Evidence on what feedback leaves

The review found Figure 5's two worlds weak (ACI is within 0.017 of its level in every past there) and pointed to two
stronger pieces of evidence that the paper had and did not use.

**(a) Real data: the state's effect under feedback.** We put ACI's daily coverage in place of the pooled certificate's
in the paper's own account of the state's effect and ran the account unchanged, so the series, the days and the
intervals are the paper's.

| after a bad day, coverage less 0.8 | Electricity (293 series) | Traffic (451) | New England (8 zones) |
|---|---|---|---|
| pooled rule, state ignored | +0.010 (−0.009, +0.029) | +0.024 (+0.015, +0.035) | +0.015 (+0.005, +0.024) |
| ACI aimed at 0.80 | −0.025 (−0.033, −0.016) | −0.021 (−0.026, −0.016) | −0.032 (−0.038, −0.025) |
| ACI aimed at 0.82 | −0.002 (−0.010, +0.006) | +0.001 (−0.004, +0.007) | −0.008 (−0.015, −0.002) |

ACI averages 0.800 on each data set and covers 0.775, 0.779 and 0.768 on the fifth of days that follow a bad one. A bad
day lowers its coverage by 0.024, 0.022 and 0.032, about half of the effect on the pooled threshold (0.055, 0.041,
0.054): feedback reacts to the bad day's misses, which halves the effect and does not remove it. With the margin that
holds its quarters (0.82), ACI covers 0.798, 0.801 and 0.792 after bad days, so that margin is spent there. Table 3 has
the row for ACI aimed at 0.8; the rest is in Appendix D.6.

The reviewer's own numbers for Run S (effect 0.019; 0.782 after bad days, 0.805 after good ones) are on Run S's
certified days of 168 series. Ours are on the account's days (the pooled rule's certified days, 293 series), so that
the row sits in Table 3 beside rows computed the same way. The two agree in sign and size.

**(b) Simulation: a law that moves faster than feedback repays.** Figure 5 has a third panel, the oscillating world of
the paper's own synthetic study (the mean is rising at the target). Every baseline is below 0.9 in all 500 pasts there,
ACI at a median 0.860; the certificate with known costs fails in none. The panel also shows our own learned-rate rule
failing in 83% of pasts, which the text says: steady drift excludes a law that reverses. Section 4.2 adds the break in
the target period, where ACI is below in every past as well.

## 4. The mechanism

**Before.** "feedback repays a miss after it happens", offered as the reason ACI's quarters vary less than chance.

**Now.** The lag-one autocorrelation of ACI's daily coverage is +0.15 (split conformal +0.37, the certificate +0.34):
a badly covered day is still followed by another more often than chance. The appendix says that feedback bounds the
running total of misses and repays over weeks, and the body says only that it bounds the running total.

## 5. Limitations carried from earlier rounds

They are stated as they were, in one paragraph: two of four stated bounds were exceeded on a fifth to a third of later
dates; certifying a state's effect was rarely affordable; the records of runs fixed in advance are our own. The
paragraph now also says that for a quarterly average online feedback is the better tool, with the two numbers.

## The two questions

**State the practical claim as "a level known in advance" and drop the comparison with centred rules from the
abstract?** Done (point 1).

**Does the certificate given the state have a smaller state effect than ACI on the days it certifies?** No, and the
paper no longer leaves room to read it that way. Theorem 2 does not shrink the effect. It promises a level for each
state: 0.60 after bad days on electricity, which was kept by +0.145, on the fifth of bad days it could afford, and on
none in New England. A stated offset pays for the effect in the level. ACI promises nothing per state and covers 0.775
against a target of 0.8. Section 4.1 and Appendix D.6 say this in those words.

## File names (your request during this round)

The paper and the supplementary notes no longer name script, protocol or output files. Every such mention was in the
appendix (40) or the notes (23): 41 parentheses that held only file names were removed, and 15 places that used a
file name beside other words were reworded ("its record is in the supplement", "the same computation checks the lemma's
constants"). An R package name and a data column name remain, since neither is a file. The supplement's README still
ties each script to what it produces.

## Shorter

The paper is 41 pages (was 42); the body still ends on page 8, with Figures 4 and 5 and Table 3 on page 7.

- Body: a recommendation that Section 3.2 already makes was removed from Section 4.1; Table 2 lost two rows and
  gained one; Table 3 lost two rows and gained one; several details now stand only in the appendix, where they
  already were; the Impact Statement is five lines shorter.
- Appendix, to the supplementary notes (13 pages, was 12): the table of the stated offset at other safety factors, the
  audits of inputs within states, the label simulation behind "what the checks cannot see", the direct check of
  Theorem 1 with fixed weights, and details of coverage by weekday. Each but the direct check leaves a sentence with its headline
  number.
- Appendix, removed: sentences that described earlier versions of the paper.

## Not done

- A margin for ACI chosen on a burn-in, and an online rule with a stated offset for the state. Both are named as
  untested (Appendix D.6 for the first; the second is the natural next experiment and is not in the paper).
- The hourly form of ACI in the account of the state's effect. The reviewer's check found it within 0.001 of the
  day-ahead form on Run S; the script computes the day-ahead form, which is the certificate's setting.
- No new review was run on this version.
