# Response to the review of the restructured paper (round 7)

The review found one number that did not hold up (Figure 2's right-hand column), an abstract that claimed slightly more
than is proven, a teaser whose headline number was true of any rule, thin real-data baselines, two items that had left
the paper, and a set of small regressions from shortening. We treat these as one problem: in several places the paper
said more, or less, than its evidence. Each change below makes a claim and its evidence the same size.

## 1. Figure 2: the comparison is now in a unit every rule shares, on eight series, and scoped

**Cause.** "Effective days" was computed after summing each day's 24 scores. That unit fits our rule, whose weights are
equal within a day, and overstates rules that pick scores within days.

**Change.**
- The column is now the effective number of **scores**, computed per score: split conformal 12,960, NexCP 196, HopCPT
  5,170, DistMatch 1,379, ours 3,351, ours given the state 1,778. The reviewer's recomputation (215 and 57 day-equivalents
  for HopCPT and DistMatch) is these numbers divided by 24. Appendix E.1 says why the day-level number was wrong.
- The measurement is repeated on **eight series** picked by the same written rule (Appendix E.1, new table), with the
  median and range of each rule's effective scores and of its weight on days older than the certificate's window.
  Across the eight series the certificate's effective sample is set by its stated costs (3,111 to 3,621 scores), while
  HopCPT's ranges from 1,003 to 8,692 and DistMatch's from 108 to 3,322.
- The DistMatch panel's dependence on the match threshold is stated: 0.1 is the released configuration's value; at 0.5
  the leaf is the whole past, and the table has that row.
- The tick now reads "186 days" and the caption says what it is.
- **Scope.** Section 2 now says that the figure shows what the learned-similarity rules draw on, not how they cover, and
  that we do not evaluate their coverage. We did not run their authors' code. The abstract no longer says "conformal
  baselines fall short"; it names the rules that were run (see 3).

## 2. The abstract states what is certified

The certificate is for a reference law the user states. The abstract now says so, and says what separates that from
coverage given the whole past: the next period's own displacement, of which the part an observable state reveals can be
measured and then stated or certified. This is what Theorem 1 and Section 4.1 establish, no more.

## 3. Real-data baselines, and what the teaser can and cannot show

**Cause.** "Below 0.8 in half of the quarters" is what any rule centred on 0.8 does. The table lacked the online
baselines, and the teaser's caption had lost the number that carries information.

**New evidence (Run S, computed for this version; `revision_runS_online.py`).** NexCP and ACI on the same 168 series,
days and quarters, at the nominal and at the certified level; ACI both hourly and day ahead (one threshold a day, the
certificate's setting).

| Rule, aimed at 0.8 | Quarters below 0.80 | below 0.75 | SD across quarters |
|---|---|---|---|
| Split conformal | 50.6% | 16.7% | 0.059 |
| 28-day window | 53.3% | 0.7% | 0.018 |
| NexCP | 11.3% | 0% | 0.008 |
| ACI, hourly | 50.1% | 0% | 0.007 |
| ACI, day ahead | 50.6% | 0% | 0.008 |
| Certificate (level 0.889) | 1.5% | 0.2% | 0.035 |

At the certified level, ACI and NexCP have no quarter below 0.8. As a benchmark, each series' days were put in random
order 200 times: split conformal then has 3.6% of quarters below 0.75 (SD 0.034), and ACI's quarters have SD 0.013.

**What this shows, and what the paper now says.**
- Split conformal's spread is real: one quarter in six below 0.75, against one in 28 by chance. This is the teaser's
  number now, in the figure and its caption.
- **ACI holds its quarterly average more tightly than chance would** (0.008 against 0.013), because feedback repays a
  miss after it happens. We report this plainly: on realised quarterly averages an online rule with a small margin does
  as well as the certificate at narrower intervals (Section 4.1 and Limitations).
- That is control of the realised average, which is ACI's guarantee. It is not a statement about the next threshold
  given the past; where that can be computed, ACI is below its level in half of the pasts (Figure 5).
- A promise of at least 0.8 needs a margin, whatever the rule. At the certified level every rule keeps it; at the level
  for a tenth of the drift the certificate's own weights do not (11.9%). This is Corollary 1 on real data: the margin is
  firm, the window soft. Section 4.1 says that the runs test the level, not the weights.
- Table 2 carries NexCP and ACI rows; the abstract's last sentence is now "rules aimed at the nominal level, online
  ones included, fall below it about as often as not".

## 4. Nothing a claim rests on is outside the paper

- The lower bound on where certification starts is stated **with its proof** in Appendix B.3 again.
- The four development series are named in Appendix D.1.

## 5. Questions

- *Authors' code for HopCPT and DistMatch on Run S.* Not run; see the scope statement in 1.
- *Why are the label and the bad-day state different partitions?* The label splits days at the median and was fixed
  before Run S; the state looks at the tail and was chosen after Run S, when the account showed what the label leaves.
  Section 4.1 now says this in one sentence.

## 6. Regressions from shortening

"Burn-in", "pooled" and "flags" are defined where first used. "About 0.05 on all three" is "0.04 to 0.055". The 311
series are accounted for (168 certified, 142 never, one on too few days to count). Figure 5's caption explains the bold
numbers again, and the text beside it quotes the figure's own measure. Table 3 gained the two shortfall rows, so the
statement that the state is not sufficient has its numbers in the body.

## What did not change

No theorem, no earlier number. The certificate's weights are still not shown to matter on real data, and the review's
point that the certified margin exceeds what these series needed is now in the Limitations.
