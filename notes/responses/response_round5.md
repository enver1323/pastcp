# Response to the fifth review

We thank the reviewer for running the control we should have run. It changed our understanding, not only our wording, so we start with what it showed us.

## The core problem, and the fix

"Conditioning on a state" was doing two jobs at once, and the paper did not separate them:

1. choosing *where the threshold sits*, i.e. which past days are pooled;
2. deciding *what may be claimed* about that threshold once the state is known.

The reviewer's control shows that on these data job 1 hardly matters. On the 9,795 bad days that both rules certify, the pooled threshold covers 0.794 and the state-weighted one 0.773. Everything the earlier versions credited to conditioning came from job 2.

The paper's own framework has the language for job 2. Every quantity a certificate rests on is either **certified** from the data, inside the high-probability event, or **stated** as a bound and audited later (Table 1: drift, dispersion, label gap, allowance). The state's effect on the next day, F^(s) − F⋆, is one more such quantity, so a rule has exactly three honest choices:

- **ignore** it: Theorem 1 then claims coverage of the pooled reference law only;
- **state** it: an offset per state, fixed in advance, through Theorem 1(ii);
- **certify** it: Theorem 2.

The paper now presents these three as a menu (Section 3), runs all of them from **one set of inputs** on the same series (Table 16), and says which wins and why. Theorem 2 is no longer the hero of the real-data story. It is the option that holds when the state's effect cannot be stated in advance, and both the simulation and the data say when that is.

## 1. The two real-data gains were credited to the wrong cause

Agreed. Both claims are gone. Table 16 now carries the reviewer's control as its first column, with every rule on the 294 series where all four new rules qualify. Comparisons use each series' mean coverage over a state's certified days. "Significantly below" means more than two standard errors below; this replaces the per-day shares the reviewer rightly called noisy.

| After a bad day | Ignore (pooled, 0.8) | State: lower promise | State: raise level | Certify (Thm 2) | Run S |
|---|---|---|---|---|---|
| days certified | 82% | 82% | 46% | 19% | 92% |
| promise (median) | 0.80 | 0.73 | 0.80 | 0.60 | 0.80 |
| series below / significantly | **82 / 13 of 293** | 2 / 1 of 293 | 1 / 1 of 163 | 1 / 0 of 118 | 3 / 1 of 155 |

After a good day, no series is below its promise under any rule.

- **"309 instead of 168"** came from dropping Run S's label: the pooled rule, with no label and no state, qualifies 310 series. The paper now says this.
- **"Means the same"** came from promising less. On electricity the cheapest way to promise less is a stated offset, not Theorem 2: it promises 0.73 on 82% of bad days, where Theorem 2 promises 0.60 on 19%. The paper says so in those words: "On these data, stating is the better choice."
- **What conditioning changes is the claim, not the threshold.** This sentence is now in the paper, with the 0.794 against 0.773 comparison.

## 2. The control is the evidence the paper lacked

Agreed, and it is now the headline of the state analysis. Ignoring the state, a pooled promise of 0.8 fails after bad days on 82 of 293 series (13 significantly) and after good days on none. This is the paper's central identity seen on real data: the pooled claim holds for its reference law, while the target's displacement, which no pooling pays for, is large and tied to the state. It is in the abstract, in Section 8 and in Table 1.

## 3. Sufficiency of the state

There is now a formal statement, Corollary 2 (proved in Appendix A):

- **The definition.** A state is (ε, η)-sufficient if P(D₀^{(s)}(u_s) < −ε) ≤ η.
- **The result.** Under Theorem 2 with such a state, P(certifies and G_J(q̂) < 1 − α_s − ε) ≤ δ + η.

Only one threshold per state matters, because q̂ ≥ u_s implies G_J(q̂) ≥ G_J(u_s). The paper says that sufficiency can be refuted but not verified, and how the audit identity refutes it. The new Table 18 is that audit, answering the reviewer's question 2: the state is **not** sufficient.

- **After a good day.** Under Theorem 2 the margin is 0.085 on the first good day after a bad one and 0.108 eight to thirty days later.
- **After a bad day.** It is 0.161 on a first bad day and 0.130 on later bad days in a row.
- **Under the pooled threshold**, a second bad day in a row is covered 0.014 *below* 0.8.

The margins absorb this here. Corollary 2 prices it as an ε of a few hundredths.

## 4. The simulation could not fail

Agreed; it is replaced (Table 17, `revision_state_sim2.py`).

- **The state is computed from the scores**, exactly as on the data.
- **Shocks persist**, with persistence 0.7 and size 0.25. These values give the electricity series' share of bad days and its coverage drop after them. The state is therefore informative but not sufficient.
- **Truth.** Coverage given the state and given the past are both exact: the law given the past comes from a grid filter.
- **Rules.** Every rule is the data's own, with inputs stated from a burn-in.
- **Worlds.** Drift at 0.5, 1, 2 and 4 times the stated rate, plus a world where the state's effect grows after the burn-in.

What it shows. Failures are certified pasts below the promise given the state, as a share of the pasts whose target is in that state. Theorem 2's bound is 5% per state.

| world | state | ignore (pooled 0.8) | state: lower promise | state: raise level | certify (Thm 2) | Thm 2, given the past |
|---|---|---|---|---|---|---|
| drift as stated | bad | 80.3% | 2.0% | 0.9% | **0.0%** | 0.5% |
| drift ×2 | bad | 93.8% | 6.7% | 2.1% | **0.0%** | 1.4% |
| drift ×2 | good | 0.5% | 0.5% | 0.5% | **1.0%** | 6.4% |
| drift ×4 | good | 12.8% | 12.8% | 12.8% | **20.4%** | 20.3% |
| the state's effect grows after the burn-in | bad | 77.6% | **31.4%** | **24.4%** | **0.0%** | 0.9% |

- **It can fail now.** Theorem 2 holds its bound up to twice the stated drift and fails at four times it (20% in the good state), the same point at which the certificate fails on resampled real pasts (Section 8 item 3).
- **Ignoring the state fails given the state** in 70–99% of bad-state pasts, in every world.
- **Stating fails exactly when the state's effect moves after the burn-in** (31% and 24%). Certifying does not. This is the trade-off the paper now states.
- **Coverage given the past.** The state is not sufficient here: D₀ < −0.02 in about a third of pasts. Even so, Theorem 2's failures given the full past stay at or below 1.4% after bad periods while the stated drift holds (2.9% and 6.4% after good periods, at the stated and twice the stated drift), because its margin absorbs the shortfall. Corollary 2 bounds them by δ + η.

## 5. The cycle was measured against the wrong yardstick

Agreed, and the cycle is now **paid, not measured**. For any weights, a cycle profile of range 2g moves the weighted mean by at most g·Σ_p|W_p/W − 1/7|, which is computable from the realised weights. Every rule pays this in its level, just as it pays the allowance e (Section 6, and the proof of Theorem 2).

- **What age weights pay.** Their imbalance is tiny (Lemma 5), so they pay almost nothing (median 0.0007).
- **What state weights pay.** Median 0.0032 after good days and 0.0102 after bad ones.
- **The measured cycle term never exceeds what was paid** (99th percentiles 0.0040 and 0.0109).

## 6. The inputs were audited for a different law

Agreed, and the audit found a real problem.

- **The old dispersion was wrong for the bad state.** Within the bad state, the later dispersion exceeds Run S's stated φ in 60% of series, against 11% over all days.
- **The fix is a principle:** each input is stated for the law it bounds. Each state now states its own φ_s from the burn-in's days in that state, never below the pooled φ (median 3.7 after a bad day, against 2.7).
- **The per-state value is exceeded about as often as the paper's other stated inputs:** in 32% of series, against 19% for dispersion and 33% for the label gap (Table 1).
- **Drift within the bad state** exceeds the stated rate in 25% of series, against 17% over all days. That estimate rests on few days per block, and Δ stays common to the states.

## 7. Limits: a pre-specified test on new data

The reviewer has asked for a test of the state analysis fixed in advance in three rounds. It is now done, on a second domain (Section 8 item 6, Appendix E.7, Tables 22–23).

- **The data.** Road occupancy of 848 freeway sensors (2015–2016), from the same public release whose electricity file reproduces Run S. No run had touched them.
- **Fixed before scoring.** We wrote the protocol (`traffic_protocol.md`), then hashed it, the rule file and the checks script (`traffic_protocol.sha256`, 07:31 UTC), before any traffic day was scored. Every constant is carried over from electricity unchanged.
- **The outcome.** All three checks and all three predictions were met:

| | bar | result |
|---|---|---|
| T1: certificate given the state, sensors significantly below after good days | ≤ 5% | 0.0% (0 of 450) |
| T2: the same after bad days | ≤ 5% | 1.1% (1 of 89) |
| T3: stated offset, sensors significantly below after bad days | ≤ 5% | 0.4% (3 of 848) |
| P1: ignored, below 0.8 after bad days minus after good days | ≥ 10 points | 15.0 points (127 vs 0 of 848) |
| P2: bad days certified, certificate given the state vs stated offset | smaller | 9% vs 68% |
| P3: margin on the first good day after a bad one vs 8–30 days after | lower | 0.112 vs 0.116 |

P3 held only narrowly, and the paper says so. Certifying the state's effect costs more days on traffic than on electricity (9% of bad days), and stating is again the better choice there. With this run, the state analysis no longer rests only on post-hoc evidence, and the real evidence is no longer only electricity.

## Smaller points

- **The abstract** no longer claims more series or "the same meaning". It reports the failure of the ignored state, the three choices, and the run fixed in advance.
- **Days below the promise** is gone; series means and two-standard-error significance replace it.
- **Table 16 compares all rules on common series.**
- **Why the promise after a bad day is low.** It is set by what the state can pay for, Theorem 4's count, and the paper now says what would raise it: a stated offset (0.8 on 46% of bad days), or a longer usable window, i.e. a smaller drift.
- **Theorem 2** now names u_s, the (1 − α_s)-quantile of F^(s), and the per-state dispersion φ_s.

## Answers to the questions

1. **What does Theorem 2 give that Theorem 1(ii) with an offset per state does not?** It gives a guarantee that does not rely on the offset staying where the burn-in saw it. The offset was exceeded in 30% of later series-quarters, by more than 0.03 in 13%. On electricity the pooled margin absorbed that, so stating was the better choice. When the state's effect moves after the inputs are stated, the offset fails and Theorem 2 does not: in the simulated world where the state's effect grows after the burn-in, the offset rules fail given the bad state in 31% and 24% of pasts, Theorem 2 in none. The cost is days: on bad days, 19% certified against 82%.
2. **Is coverage flat within a state?** No (Table 18; point 3 above).
3. **Does Theorem 2 hold δ when shocks persist and the state comes from the scores?** Yes, up to twice the stated drift: at most 1.0% failures given the state against a bound of 5%. At four times the stated drift it fails (20.4% in the good state), so the test has power.
