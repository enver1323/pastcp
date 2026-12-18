# Response to the second review

We thank the reviewer for checking the proofs again and for pressing on what the certificate states. The first
concern turned out to be the root of most of the others, so we answer it first and at length.

All numbers below refer to the revised PDF. Everything computed for this round is labelled "computed for this
revision" in the paper, and the script and outputs are in the supplement additions (`revision_target_audit.py`).

---

## 1. "What is certified under dependence is not coverage given the past"

You were right. We had not said which coverage a certificate is about, and we have now rebuilt the theory around
that question.

**The root.** Under independence, "coverage given the past" is unambiguous: the next period's law does not depend on
the past. Under dependence the paper certified coverage of a *reference* law (a period of the target's cycle, given a
label), while a user wants coverage *given everything known*, G_J(q̂). The two differ by a term the paper never wrote
down: how far the next period is displaced from the reference. That term is the paper's own "unseen step" in its
sharpest form.

**What changed.**

- **The identity has a third term (eq. 1).** Coverage given the past = level − weighted mean displacement of the past
  + the target's own displacement − noise. The two displacements differ in kind. The past's is an average over many
  periods, so a certificate can bound it on average. The target's is one period's, not yet seen, so no amount of past
  data pays for it.
- **Theorem 1 has a part (ii).** Outside the same failure event, coverage given the past is at least
  1 − α + D₀(u⋆). If the user states a cost c₀ bounding the target's displacement from below, running the rule at
  α − c₀ makes it valid given the past. The proof is three lines (Appendix A.1, Step 3).
- **The target's displacement can be audited, exactly in mean.** For any set of targets chosen from what was known
  the period before, the mean of their observed coverage equals the mean of their coverage given the past (Section 3,
  last paragraph). It cannot be certified, by the resolution theorem.
- **The abstract and introduction now say what is proved.** The certificate covers the reference, and coverage given
  the past differs by the target's own displacement, which is stated or audited.

**Your question 1, answered on the runs' own per-day files** (new item 5 of Section 8, Table 16, Table 1's last row).
Coverage given the past on the certified days of the stated-drift run (Run S):

| State known the day before | Share of certified days | Mean coverage given the past | 95% interval |
|---|---|---|---|
| all certified days | 100% | 0.885 | 0.883–0.886 |
| previous day below 0.8 | 19% | 0.821 | 0.816–0.825 |
| previous three days averaged below 0.8 | 12% | 0.811 | 0.805–0.816 |
| previous day at or above 0.8 | 81% | 0.899 | 0.898–0.901 |

- **Pooled**, no observable state falls below 0.8.
- **Per series**, a bad day lowers the next day's coverage by 0.075 in the median series. On 24 of 164 series coverage
  after a bad day is below 0.8, by a median of 0.018 and at most 0.089. If the effect were the same on every series,
  sampling noise alone would put about 5% of them below 0.8, not 14.6%.
- **Learned-drift run (Run L):** coverage after a bad day is 0.825, and no series falls below 0.8.

We report this in the body and the limitations, not only the appendix. The theory also says what to do about it,
untested here: the runs' label (yesterday's *mean* score) misses a persistence in the *tail*. A label on the tail
(Proposition 11) or a stated c₀ (Theorem 1(ii)) prices it.

## 2. "The real-data runs do not support the new part of the theory"

We agree the runs test a level and not the window. The revision now explains *why*, and the explanation follows from
the theory rather than conceding to it.

- **Quarterly checks see displacement, not noise.** They test a quarter's mean coverage. Item 2 of Section 8 shows that
  real dependence adds no bias to mean coverage, so a 90-day mean averages away the noise of each day's threshold. It
  therefore ranks windows by displacement alone, and short windows have the least.
- **The claim is about single periods**, where noise counts. Only the resampled pasts measure that (item 3). There the
  certificate fails in 0.5% of pasts at the stated drift and reaches δ at about twice it.
- **Corollary 1(d) predicts which window is safest at the certified level.** At a given margin, the most
  drift-tolerant window grows as κ². The certificate's κ² is 5.1 times a normal approximation's, so under near-normal
  noise the most tolerant window is about a fifth of the certificate's own. That matches what the data show: about a
  month of days rather than six months.
- **The misfit of the linear cost at short lags** stays in Table 1 and in the limitations.

What the runs do show is stated as such: a level fixed in advance from the first 180 days of each series was kept.

## 3. "The positive result is thin"

We agree, and we now say so in the paper's own words. The introduction ends: *"The positive theorem is a modest
one-sided extension of known bounds; the lower bounds, the resolution theorem and the steady-drift class say what no
rule can do and what it takes to do more."* Specifically:

- **α in Han et al.** You were right that α enters their stochastic term as √(α(1−α)/B). Appendix F's table and text
  now say so, and add that balancing their bound gives the same (αΔ)^{1/3}. Section 7 says the same.
- **The lower bounds are stronger. New Proposition 4** answers your question 3. A period whose b scores are b/φ
  independent draws, each repeated φ times, has dispersion exactly φ and shows a rule only b/φ scores. So every lower
  bound (Theorems 2–4 and 6) holds with b/φ in place of b over periods with dispersion up to φ. With Proposition 10(iii)
  for the upper bound, the margin under drift is (αφΔ/b)^{1/3} from both sides. Dispersion costs exactly its factor in
  sample size, which no prior result shows for dependent periods.
- **The new contribution is a separation.** Theorem 1(ii) splits the past's displacement, which pooling can pay for on
  average, from the target's own, which it cannot. This sharpens the paper's thesis: certification needs an assumption
  on the step not yet seen.

## 4. "Two kinds of evidence are weaker than the abstract suggests"

- **Injected drift** is now titled "the identity holds in mean", and the text says it tests no certificate: since (1)
  is an identity, it shows only that real dependence adds no bias to mean coverage. It has left the abstract. It now
  serves a purpose in the argument: it is why quarterly checks see displacement and not noise.
- **Resampled pasts:** the text now says that seasons enter only through the displacement, which is exact by
  construction, and that what is measured is the noise term under within-cycle dependence.
- **Approaching δ:** item 3 now states the boundary. Failures reach δ = 10% at about twice the stated drift, so the
  certificate's room is a factor of two in the drift. Synthetic failures stay low (at most 1.4%) because the bound
  assumes a variance and nothing about tails; the paper says this is the price of that choice.

## 5. Presentation

- **Notation clashes removed.** J counts periods everywhere (n is gone from the theory, and Theorem 5 writes Jb).
  The range term is now ϖ, not ρ, which is only the drift rate. The martingale in the proof of Theorem 1 is now Ξ, not
  M, which is only the steadiness constant.
- **Figure 1's caption** says that WF there uses Theorem 7's two-sided constant, and points to Table 5 for Theorem 1's.
- **General units throughout.** Observations are periods of b scores, a cycle is P periods, and drift, windows and rates
  are per period; days, weeks and b = 24 appear only as the electricity instance. The weekly-cycle lemma is now proved
  for any cycle length P (Lemma 5). Its constants reduce exactly to the paper's for a week, so no reported number
  changed, and they were checked numerically for every P up to 400.

## Smaller points

| Point | Change |
|---|---|
| "Abstains on 143" | "never certified on 142 … and on one too rarely (under 90 days) to qualify" |
| "9 of 12" hides that three have few certified days | Section 8 gives 59–80%, 3–29% and none, series by series |
| "Theorem 1 is stated for this" too strong | Now "Theorem 1, with its budget filled in as Appendix C does, is stated for this" |
| Table 1 mixes sources | Caption now says: drift audited on eleven regional series, the rest on Run S's 168 client series |
| Only δ = 0.1 and electricity load | Kept as limitations; Remark 3 gives the menu at δ/T |

## Your questions

1. **Coverage given yesterday's misses on certified days?** Answered above (Table 16): 0.821 pooled after a bad day,
   and below 0.8 on 24 of 164 series.
2. **Lowest level at which a 28-day window passes Run S's checks?** We could not compute this. The supplement keeps
   each day's coverage at the levels that were run (nominal and certified), not the hourly scores, and no unused data
   remain. What we can say: it passes at the certified level (median 0.889; 0.06% of quarters below 0.8) and fails at
   the nominal one (53% below).
3. **A lower bound for periods with dispersion above one?** Yes: Proposition 4, above.

## What remains a limitation

The certificate is for a reference law unless a target cost is stated. The stated bounds are audited, not verified. The
margin is 1.5 times what resampled pasts need. All real evidence is on electricity load.
