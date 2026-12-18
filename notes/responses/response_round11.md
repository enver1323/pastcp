# Response to the two reviews of 18 December

Both reviews read the 41-page version. The paper is still 41 pages, the main text ends on page 8, and the notes are
14 pages. Review A is the "weak accept, leaning accept" review; Review B is the six-page author review with its
script. Every number added below comes from `revision_review_audits.py` in the supplement and was checked against the
text after the last build.

## What both reviews found

**Table 11 compared a share within a state with a bound on a joint probability.** Theorem 2 bounds the probability
that the target is in a state, is certified and fails, by delta/K = 5%. The table reported failures as a share of the
pasts in that state, and said 5% bounded it. The right bound for that share is 5% over the state's share of targets.

- Table 11 now shows three things per state: the share of targets, the failure share within the state, and the joint
  share, which is the one the theorem bounds.
- Up to twice the stated drift the certificate fails in at most 1.0% of a state's pasts and 0.7% of all pasts. The
  bounds are 5% for the joint share, and about 7% (good) and 18-20% (bad) for the share within a state.
- The main text says after Theorem 2 that the bound is joint with the state, and the proof says why it cannot be
  better for a state read off the scores.
- The caption said a fifth of periods are bad; in the simulation a quarter of targets are. Corrected.

**Theorem 4 lacked the cap tau <= alpha/2.** The lower-bound family exists only up to alpha/2. The statement now reads
tau <= min{tau_b, alpha/2}, and the proof says what fails beyond it.

## Review A

| Point | What changed |
|---|---|
| Theorem 2 is stated period by period, the rule is run with allowances | One sentence after Theorem 2: costs enter through weighted means, so what the past says beyond the state is paid on average, by an allowance. |
| DtACI was announced by Run L's protocol and missing from Table 5 | Table 5 has DtACI's two columns, from the run's stored report. It is flagged on 1.1-2.8% of certified days at level 0.8 and 0.7-4.5% at 0.9, fewer than ACI in 11 of 13 rows, at the same widths. |
| Would a tighter concentration bound reduce abstention? | Appendix D.3 answers with numbers. Freedman's inequality in its original form and the variance proxy (alpha+mu)(1-alpha-mu) are both valid; together they lower the margin by 9% (0.047 to 0.043; 11% with the budget on average). That is a quarter of the way to what resampled pasts need. The margin grows as kappa^(2/3), so no inequality buys much more. The runs keep the constant they were fixed with. |
| HopCPT and DistMatch are shown but not evaluated, while ACI and NexCP are | The appendix no longer says they "are not competitors", which applied to ACI and NexCP too. The reason given is the one that holds: our one-sided re-implementations did not reproduce published behaviour. |
| Table 2 has dashes under Run L | The caption says NexCP and ACI with one threshold a day were computed on Run S only. |
| "Flagged days" undefined in the body | Defined where first used. |
| Run names differ between body and appendix | The appendix says Run L and Run S throughout; one sentence maps them to the supplement's file numbers. |
| One forecaster, two domains | Stated in the Limitations. No new data was added. |
| Missing factor 2 in the proof of Theorem 3(b); stray dot over M | Neither is in the PDF or the source. No change. |
| Label versus bad-day state | The body already separates them where Table 3 is introduced. No change. |
| Notation differs between body and appendices | Not changed. Remark 1 translates; unifying it would touch every proof in Appendix C. |

Not done for Review A: DtACI on the bad-day and weekday account (the second half of its question 2). The contribution
now says "fixed-step feedback at one step size only", which is what was measured.

## Review B

| Point | What changed |
|---|---|
| "A reference law the user states" invites "then take its quantile" | Abstract, introduction and Setup now say the rule does not know the reference law; the user states only how far the past may lie from it. |
| Theorem 5(ii) fails if the rate bound exceeds the grid | Part (ii) now asks that the grid reach M(1+2 omega)/l, the largest value the bound can take. The paper's grid reaches 1.05, where 0.05 is needed in the synthetic study. The review's example (0.2 against a claimed 0.022) is in the audit script. |
| Run S: "11.9% of the same quarters" | 1.5% is of 1,566 quarters and 11.9% of the other arm's own 1,680, which is the comparison the protocol fixed. On identical quarters and days it is 195 of 1,566, 12.5%. The body gives both; Table 2's caption names the second denominator. |
| "147 series have none" does not add to 168 | Five qualifying series have no quarter with 45 certified days. The sentence now says so. |
| Run S: does the burn-in carry weight? | It does, on 22% of certified days, and phi and d were computed from it. The appendix says so and that Theorem 1 does not cover those days as stated. On the 106,982 days whose window lies after the burn-in, all 168 series have mean coverage of at least 0.865 and 19 of 1,243 quarters (1.5%) are below 0.8. |
| Run L uses constants from later dates | Body and appendix call it a test of transfer. The appendix also reports the forward version that was already in the notes: bounds from each series' first 1,096 days certify 66-100% of the later days of the six long series at coverage 0.873-0.891. |
| A quarter's share of low series is not an estimate of delta | The sentence is gone and Figure 4(d) has no line at delta. The appendix says where delta is read: in Figure 4(c), where pasts are resampled. |
| The cycle term: text says it is paid, the runs paid none; e' missing from the body | Section 3.4 says Runs L and S paid no separate term, and names the variance allowance. The audit now gives both weighted means: at most 0.0014 against the level allowance and 0.0022 against the variance allowance, exceeded on none of 168 series. |
| The guard "abstains" under reversal | The body now says the guard misses fast reversals with days as periods: at a peak 48% of pasts fail with no diagnostic firing. |
| The state's effect is measured at the rule's own thresholds | Said in the body and in the appendix, with what it would take to equal Definition 2's quantity. |
| Corollary 3 needs its regime and its probability | (i) asks for a history of at least eps*/Delta steps; (ii) holds at P0 with probability 1 - delta, which is stronger than before and has a two-line proof. |
| "Exactly", "smallest" | Narrowed: the optimality of water-filling is for the bound with the range term left out; dispersion is priced in the lower bounds for phi dividing b. |
| Binary divergence in place of Pinsker's inequality (improvement A) | Adopted. Theorem 3(b) now holds with probability 1/2 when V(eps) <= alpha(1-alpha)L_delta/4, with L_delta = log(1/(4 delta (1-delta))) >= L/2 for delta <= 1/16. The necessary and sufficient counts now share log(1/delta): about alpha log(1/delta)/eps^2 observations within cost eps. The earlier form stays in the proof, where Theorems 4 and 6 use it. |

Not done for Review B, and why:

- **Exact minimax characterisation (improvement B).** The review's numbers reproduce (103 against 576 observations per
  group), but it needs a proof and a novelty search, and it covers independent scores only.
- **New synthetic design, new Figures 1 and 2, a new title.** These are choices about the paper's shape, not errors.
- **A fixed-threshold estimate of the state's effect.** The text now says what was measured; the estimate itself was
  not computed.

## What moved to keep the length

The main text gained about fifteen lines of disclosures. To stay within eight pages and 41 in all:

- From the body: the Gaussian example after Assumption 1, the dispersion figures of the development series, and a few
  one-line remarks. The first two remain in the appendix or the notes.
- From the appendix to the notes: the start-floor proposition with its proof (its statement stays in Appendix B.3 as a
  sentence), the guard's verdicts on the development series, and the paragraph on the series where the certificate
  abstains. A paragraph on costs at the threshold that repeated the notes was dropped.
- Numbering: Propositions 8 to 11 are now 7 to 10. Theorems, tables and figures keep their numbers.
