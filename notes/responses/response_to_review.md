# Response to the review

We thank the reviewer for a report that checked the proofs, recompiled the paper and recomputed our tables. The six
concerns share one root, and we have rebuilt the paper around it instead of answering them one by one.

**The root.** The paper's organising identity says that coverage is the level, minus the displacement of the past at
the threshold, minus noise. But the old Theorem 1 was stated for a different object: whole score laws compared in
Kolmogorov distance, with scores that depend on the past only through a regime. Real series do not satisfy that, so
everything the data needed was added in the appendix, and the experiments ended up testing a theorem the body never
stated. The revision states the theory at the level of the identity. Everything else follows from that change.

Numbers below refer to the revised PDF. Theorems 1–6 are in the body; Theorems 7–8 are in the appendix.

---

## 1. "What is certified on real data is not Theorem 1"

It is now.

- **Theorem 1 is the theorem that runs.** Observations are periods of dependent scores (a day of hourly scores, or a
  single score). The only drift assumption is a *displacement budget*: a bound on how much more of a past period than
  of the target the target's own threshold covers. It is needed at one threshold, and only through two weighted means
  (eq. 2). Dependence within a period enters through a dispersion φ (Assumption 2); dependence between periods and
  drift enter through the displacement.
- **The old Theorem 1 is now Theorem 7** (Appendix A.2): the special case of scores as observations with Kolmogorov
  costs, kept because it also bounds over-coverage and allows regimes.
- **Section 6 says in one place what a certificate on a real series states**: the target law (a day drawn from the
  week around the target, given a label known that morning), the four sources of displacement and where each is paid,
  and the claim in a single italic sentence. Table 1 lists the four stated inputs, what each pays for, and what audits
  found.
- **"Needs no mixing" is qualified.** The text now says that no independence, mixing or stationarity is assumed
  *because* dependence is paid for through φ and through the displacement.
- Appendix C opens with a table that maps each proposition there (9–11, Lemma 5, Corollary 7) to the part of
  Theorem 1's budget it fills. Those results are unchanged; they are now instances of the body's theorem.

We verified the new statement three ways: the proof (Appendix A.1) is short and self-contained; Corollary 1(b)
reproduces the constants of Propositions 1, 9 and 11, so Table 13 is unchanged; and a direct simulation with days as
observations and shared shocks gives failure rates of 0.10–0.25% against δ = 10% (Appendix D).

## 2. "The pre-specified runs do not test the calculus"

We agree, and the experiments section is reorganised by what each kind of evidence can show.

1. *Synthetic drift* tests the claim where the assumptions are known.
2. *Real sequences with injected drift* test the identity: predicted and observed coverage agree within 0.01 in over
   90% of 294 cells. This was in the appendix; it is now Figure 3a.
3. *Pasts resampled from real weeks* are the only place where the probability in the claim can be measured on real
   noise. We say that the drift bound holds there by construction.
4. *The two runs fixed in advance* are presented as what they are: a test of a **level**.

A new paragraph, "What the runs cannot show", states your points in the body:

- At the certified level, split conformal and a 28-day window pass the same checks.
- The pre-specified prediction is mostly a margin effect. Quarters below 0.8 are 1.5% for the certificate and 11.9%
  for the arm stating a tenth of the drift; that arm's two-year weights at the certificate's level give 2.2%. We now
  read this as the calculus's own division, a firm margin and a soft window, and say that no prediction about the
  window alone was pre-specified.
- The stated bounds were audited, not verified (Table 1).
- **Your reconstruction of the learned rates is confirmed and refined** (new Table 11, Appendix E.4). The rates
  SD-WF+ selected are a median 0.7–3.1 × 10⁻⁴ a day over 190–480 weighted days. At one month they price the past
  below the measured profile on eight of nine series. In the weighted mean that the identity charges, they fall short
  on three (Dominion, PJM East, PJM West, by 0.009–0.021), less than the label allowance those series paid. We say
  plainly that on those series the level held through slack, not through the drift bound.
- **Clustering.** The 24 low quarters lie in 16 series, 23 of them in five calendar quarters. Resampling whole series
  gives 0.8–2.3% for the certificate against 9.9–14.0% for the arm stating a tenth of the drift. We also give the
  reading that needs no independence between quarters: within one calendar quarter, the share of series below 0.8
  estimates the probability the claim bounds by δ. It is at most 3.8% in each of ten quarters, against more than 10%
  in five quarters (up to 30%) for the other arm (Figure 3d, with δ drawn in).
- We call the runs **pre-specified**, not registered, throughout, and say in the body that the protocols are our own
  records written minutes before launch. The appendix also states that the third run's bounds came from later years
  of the same series.

What we did not do: run a new pre-specified test of the window. No unused data remained to fix one on. We say so.

## 3. Practical significance

The paper no longer reads as a validated method.

- The abstract says on how many series a level was promised (9 of 12 regional, 168 of 311 client), that the rules
  abstain on the rest, and ends on the two facts you asked for: the runs test the level, and a four-week window does
  as well at that level.
- Corollary 1(d) is presented as the practical reading when the stated drift is the least certain input: at the
  level one can afford, the shorter window forgives more. The data agree (Table 17).
- The conservativeness is stated with its sources (a noise constant 5.1 times a normal approximation; margin 1.5
  times what resampled pasts need), together with the reason we do not use the normal reading: it fails in 14% of
  resampled pasts.
- Stating costs at the threshold makes the certificate itself less conservative (next point).

## 4. Positioning

We went back to the three closest papers and rewrote the comparison (Section 7, and a new Appendix F with a
side-by-side table).

- Han et al. bound a two-sided error with high probability; Liang et al. bound a cumulative expected two-sided error
  and match it with a minimax lower bound; Halkiewicz bounds a marginal two-sided error with a two-point lower bound.
  At a drift of Δ per step all three rates read Δ^{1/3}. **We no longer present the rate as new.**
- What is new is the direction of the claim. A two-sided error can be driven to the oracle rate without knowing the
  drift. A one-sided certificate cannot adapt (Theorem 2 binds at the stationary world) and cannot be learned from
  data (Theorem 4). This is now the paper's stated thesis: "certifying is not estimating" (introduction, Remark 1).
- **Answer to your first question.** Our lower bounds are not implied by theirs, nor theirs by ours. A minimax bound
  on a two-sided error says that every rule errs at *some* world of the class; ours says that every *valid* rule
  over-covers at the *stationary* world. Their adaptive upper bounds show the second cannot follow from the first.
- Oliveira et al. are now described as giving marginal and empirical-coverage guarantees under stationarity.
- The Opoku and Banahene title is correct as cited: it is the title of the current arXiv version (v3). The listing
  you saw was v1.

## 5. The steady-drift class

The class is unchanged; what we say about it is not.

- The body states that both M and the horizon ℓ are *stated*, that the class excludes cycles as well as jitter, and
  (Appendix D) that our runs take ℓ as half the history.
- The body reports that under a reversal SD-WF+ fails in every past and by more than split conformal, and that the
  guard's horizon was chosen on that scenario.
- The audit of point 2 shows the axiom failing locally on seasonal loads. The limitations now say that the
  learned-rate rule needs trend-like drift, and Section 6 presents the stated-drift certificate as the form for a
  series with seasons.
- Steady drift keeps its role in the theory: it shows that certification *can* adapt, at a price M^{1/3} that is
  matched from below.

## 6. Presentation

The body was rewritten.

- One main theorem instead of a theorem plus five appendix devices. The relative-magnitudes theorem and regimes moved
  to the appendix, as you suggested, and the space states the real-data claim.
- The abstract defines its terms. The runs are named Run L (drift learned) and Run S (drift stated).
- The body uses one noise constant, states Δ per period and indexes costs by age. Appendix C keeps the notation its
  results were first proved in and opens with the map between the two.
- Figure 3 now holds the four panels the argument rests on; the other four are Figure 5.

## Smaller points

| Point | Change |
|---|---|
| Sup-norm costs are loose for a tail quantile | Adopted as the paper's formulation (Assumption 1). New Table 5: under steady drift the margin falls from 0.018 to 0.011 and the excess over the true quantile halves, with failures at most 1.4%. A late break of 0.3 sd costs 0.119 in Kolmogorov distance and 0.043 at the threshold. |
| Abstentions missing from the abstract | Added: a level was promised on 9 of 12 and 168 of 311 series; the rules abstain on the rest. |
| "Never falls short by more than 0.01" | Now restricted to steady drift in the sentence itself. |
| "Amended repeat" of the first run | Clarified in Appendix E.3 and in the compute paragraph: the amended pipeline ran once on the same series, its checks are not independent of the first run's, and we count it as part of that run. |
| δ for a certificate issued daily | New Remark 3: the expected share of certified days that fail is at most δ; all days of a year at once cost δ/365, which raises the margin at the stated drift from 0.047 to 0.076. |
| Re-implemented baselines | Withdrawn from Tables 4 and 8, with the reason (Appendix D.1). The code stays in the supplement. |
| Reference list | Set at normal size. |

## Your other questions

- **Can Theorem 1 be stated with costs local to the threshold?** Yes; it now is. The lower bounds are unaffected:
  every world with Kolmogorov costs meets the displacement budget, so a lower bound over those worlds binds every rule
  that Theorem 1 covers, and in the hard family the distance between two laws is attained at the 1 − α point itself.
- **Which real-data outcome would have refuted the window part of the calculus?** None that we pre-specified, and we
  say so. The window's U-shape is tested on resampled pasts (Figure 3b). On the real sequences, at a fixed level, the
  data favour windows shorter than the certificate's, which is what Corollary 1(d) says when the true drift exceeds
  the stated one or the noise constant is conservative.
- **What does δ mean over 881 consecutive days?** See Remark 3 above.

## What remains a limitation

A certificate is conditional on stated bounds that data can inform and audit and cannot verify. Its constants are
conservative. The probability in the claim is measured only where the truth is known. All real evidence is on
electricity load, on series that are far from independent. The limitations paragraph now opens with the first of these and states each of the others.
