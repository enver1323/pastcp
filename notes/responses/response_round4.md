# Response to the fourth review

We thank the reviewer for checking our numbers against the files and finding where the claim went further than they do. All three main concerns trace back to one flaw. Theorem 2 promised the same level in every state. A state that is rare cannot pay for that level, so the rule had two options there: promise 0.8 without justification, or abstain. It abstained, and that abstention, not conditioning, is what made the drop look smaller. We now let each state's own past decide what can be promised in it. Theorem 4's count already says how much that is, so the fix applies the paper's own result to a state rather than adding a new device. Below, each concern gets what we changed and what the data then showed. Section, table and theorem numbers refer to the revised PDF.

## 1. The headline credited conditioning with what abstention did

We agree, and the claim is gone. The sentence "nearly halves what remains of the drop within a month" has been removed from the introduction, Section 8 and Table 1. That number (0.043 → 0.024) came from leaving out the days after bad days.

The new Theorem 2 promises a level 1−α_s per state, fixed in advance. Table 16 sets the per-state certificate against Run S and against Run S withheld after bad days (the reviewer's baseline). Each rule is counted on its own qualifying series.

- **What one promise hides.** Run S promises 0.8 after both good and bad days.
  - Its margin over the promise is 0.096 after good days and 0.040 after bad ones.
  - 31% of days after a bad day fall below the promise, against 16% after a good day.
  - So the same number means less in the state where coverage drops.
- **What a level per state gives.**
  - After good days it promises 0.8; after bad days a median 0.70.
  - 17% and 15% of days fall below the promise, with margins of 0.095 and 0.132.
  - On average, 0 of 301 series fall below the good-day promise and 2 of 183 below the bad-day one.
  - So the promise means the same in both states. That is the property a claim given the state should have, and it is what we now report as the gain.
- **Against withholding.** Run S withheld keeps its good-day record and promises nothing after a bad day. The per-state certificate promises a lower level there, certifies 29% of bad days, and keeps the promise.
- **Costs, stated as plainly.**
  - Only same-state days after the burn-in carry weight. So on good days the rule certifies 53% of days on its qualifying series, against Run S's 93% (and Run S withheld's 94%).
  - The loss is concentrated early: 10% of good days are certified in the first 180 days after the burn-in, and 63–65% afterwards.
- **Why more series qualify (309 against 168).** Run S conditions on a predicted label of the day's mean and pays its stated gap: a median 0.10 on the series it could not certify, against 0.05 on those it did. An observed state costs no gap. 142 series qualify only under the state rule; one qualifies only under Run S.

## 2. No test of Theorem 2's probability

There is now a simulation where the truth is known (Table 17; `revision_state_sim.py`).

- **Setup.**
  - An observed Markov state: bad after bad with probability 0.6, bad after good with probability 0.1, so a fifth of periods are bad.
  - Scale 1.6 in the bad state, drift inside the stated rate, and a shock shared within each period.
  - The law given the state is computed exactly, and both states are evaluated on each of 2,000 pasts.
- **Inputs as stated.**
  - Theorem 2, at levels 0.80 and 0.75, never fails in either state (the bound is 5% per state). The 5th percentile of its margin is +0.040 and +0.084.
  - A pooled certificate at 0.8, weighted by age alone, fails in the bad state on every past (coverage 0.683).
- **Inputs broken.** With shocks twice and drift five times what was stated, Theorem 2 fails on 5.7% and 2.1% of pasts. This shows the test can see a failure when the inputs are wrong.

## 3. The rule as run differed from the theorem as proved

Each point is fixed in the theorem and in the rule, and both now agree line by line (Theorem 2, its proof in Appendix A, and `revision_state_levels.py`).

- **Inputs from a burn-in that overlapped the windows.** The theorem now fixes α_s and μ_s at a period J₀ and gives weight only to periods after J₀. The proof runs given F_{J₀}, under which the inputs are constants and every weight is predictable. In the rule, the 180-day burn-in states φ, each state's share, α_s and μ_s, and carries no weight afterwards.
- **The allowance e′ came from realised weights.** Since v_k ≤ μ_s, ‖v‖₁ ≥ V/μ_s. So e′ ≤ ςμ_s/√V ≤ ςμ_s/κ_s whenever the rule certifies. κ_s² is now the fixed point with this bound, a constant at J₀. The level's allowance e may still use realised weights, because it enters a deterministic inequality; the proof says so.
- **The weekly cycle under state weights.** Lemma 5 balances the week only for weights by age, and bad days are not spread evenly over the week (19–24% by weekday). The theorem now requires the costs to include any cycle, and Appendix E.5 measures it on each certified day.
  - The cycle term is 0.0004 in the median, against 0.0001 under age weights.
  - It is 0.0075 at the 99th percentile and 0.021 at most.
  - That is at most 0.063 of the water level on 99% of certified days, and 0.16 on all.
  - The stated costs did not include it; the realised coverage, which does include it, kept the promise. We say this in the paper rather than claim the cycle is covered.

## 4. Limits that remain

- The real-data reading is still post hoc, on series already scored.
- All real evidence is still electricity load.
- A pre-specified test of Theorem 2 on data no run has used (for example, the traffic file of the same public release) would be the strongest next step. We have not run one, and the paper does not claim one.
- The limitations paragraph is unchanged in substance.

## 5. Density

Section 8 item 5 is now a single comparison: one promise against a level per state, plus the simulation. The time-scale details moved to Appendix E.5. One result on window length from item 3 moved to Appendix E.6. The body still ends on page 8.

## Smaller points

- **Quarters counted two ways.** The quarters row is gone from Table 16. A claim given a state is judged per state, so the table now counts series and days below each state's promise, and Table 2 remains the only quarter count.
- **"Three coverages" with two validities.** Definition 1 now defines validity given a state, at a level that may differ by state. The section title says three coverages.
- **One level for all states.** Replaced by a level per state, as above.

## Answers to the questions

1. **What level can be certified after a bad day?** Stated per series from its burn-in:
   - 0.75 on 43 series, 0.70 on 186, 0.65 on 65 and 0.60 on 12.
   - None on 5 series, which abstain after bad days.
   - Coverage on certified bad days is 0.806.
2. **On what measure does Theorem 2 beat Run S withheld?**
   - It makes a promise after bad days, and keeps it: 15% of days fall below, as after good days, and 2 of 183 series fall below on average.
   - It covers 309 series rather than 165.
   - It does not beat Run S withheld on good days: it certifies 53% of them against 94%.
3. **Does Theorem 2 hold δ on simulated pasts with a persistent state?** Yes. It fails on 0% of pasts at a bound of 5% per state. With broken inputs it fails on 5.7% and 2.1%, so the test can detect failure.
