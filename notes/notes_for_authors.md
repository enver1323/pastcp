# What changed in the revision, and what you should check

## Round 11 (after the two reviews of 18 December)

`response_round11.md` answers both reviews point by point. What you should know beyond it:

**Theorem 3(b) is stronger, and three places state the new count.** The lower bound now uses the binary divergence
instead of Pinsker's inequality: probability 1/2 when V(eps) <= alpha(1-alpha)L_delta/4, with
L_delta = log(1/(4 delta (1-delta))). For delta <= 1/16 this is at least L/2, so the needed and the sufficient counts
share log(1/delta). The introduction, Section 3.3 and the conclusion now say "about alpha log(1/delta)/eps^2".
Theorems 4 and 6 keep their earlier form, so the lower-bound line in Figure 7 is unchanged. Please read the new proof
(Appendix A.4, twelve lines); I checked it against an exact Neyman-Pearson computation in six cases.

**The abstract changed in one phrase only.** "A reference law the user states" is now "a reference law that the rule
need not know: the user states how far the pooled past may be displaced from it". Your own abstract draft is not in the
paper. If you put it in, keep a clause saying that the bounds cover the next period as well as the past ones; Review B's
first weakness is that the certificate is for a reference law and the step to the whole past needs that.

**Four disclosures are new, and each weakens a sentence the paper used to make.**

- Run S lets the burn-in carry weight on 22% of its certified days, although phi and d were computed from it. The
  results are the same on the other 78% (1.5% of quarters below 0.8), and the appendix says the first group is outside
  Theorem 1 as stated.
- Run L's constants come from later days of the same series. The forward version was already in the notes and is now
  quoted in the appendix.
- The share of series below 0.8 in a quarter is no longer read as an estimate of delta, and Figure 4(d) lost its
  dashed line.
- The guard misses fast reversals when days are the periods (48% of pasts fail unflagged in one row of Table 19).
  The body used to say only that the guard abstains.

**Numbering.** Propositions 8 to 11 are now 7 to 10, because the start-floor proposition moved to the notes (it is
N3 there). Nothing else was renumbered. `renumbering_map.md` still compares with the round-6 paper.

**The page fit has no slack.** The main text ends on page 8 and the paper is 41 pages only because several short
clauses left the body and three pieces left the appendix. One more line in the body pushes the references onto an
eleventh page; about three more lines in the appendix add a 42nd. The last table is placed with `[!h]` for this reason.

**Not run.** DtACI on the bad-day and weekday account (Review A's question 2, second half), a fixed-threshold
estimate of the state's effect, and the exact-test comparator Review B proposes. The first is about ten minutes of
compute plus a row in Table 17.

**Still yours to decide** (unchanged): the "computed for this revision" labels; the Atlanta development series named
in Appendix D.1; the solar mentions in the notes' development record; a licence for the Python package and whether it
goes into the supplement archive.

**Not done.** No review was run on this version.

## Round 9 (after the ninth review, and your note on the page limit)

`response_round9.md` answers the review point by point. What you should know beyond it:

**The claim about feedback changed again, and this time it does not rest on a setting.** The reviewer showed that "ACI
covers below target after a bad day" is true at step 0.005 and false at 0.01. The paper now reports ACI as a family
(steps 0.005 to 0.05) and a 28-day window within the state, on all three data sets. The new reading: a bad day's effect
is the price of pooling across the state; rules that use the state remove it on average; none of them says what level
holds, and that is the only thing the certificate adds. Please read the abstract's last two sentences, Section 4.1's
two state paragraphs and the Limitations. This is a narrower claim than any earlier version made. I think it is the one
the evidence supports.

**The weekday is now the paper's real-data example of "the day in hand".** No step of ACI removes the weekday's
shortfall, and a larger step makes it worse (0.12 on traffic at step 0.02). The paper reports the same for your own
rule: the pooled certificate's margin kept the worst weekday above 0.8 after good days and not after bad days (0.79,
0.73, 0.76). That is outside the certificate's claim, which is for a day drawn from the week, and the text says so.

**Figure 5** labels the certificate's rows "WF, true costs" and "SD-WF, learned". Under the oscillation WF is an
oracle (it is given the phase), and the text now says that no rule that can be run holds there.

**Page limit.** As you said, only the main text has to fit in eight pages. The Impact Statement is back to its
original wording; it starts on page 8 and ends on page 9. The paper is 41 pages and the notes 14.

**What left the body.** The paragraph "A state whose effect is known" is now one sentence in Section 4.1 (its table is
still in the appendix). Three statements that appeared twice were removed: the reading of the identity in Section 3.1
(it is in the introduction), the abstention rule at the end of Section 3.2 (it is in Section 3.4), and "The positive
theorem is a modest one-sided extension of known bounds" in the contributions (Section 2 says the same about the rate).
Say so if you want any of them back; there are about two lines of room before the references would spill.

**Experiments a reviewer may still ask for.** ACI with a step tuned on a burn-in, DtACI (which mixes steps), and a
window calibrated within weekdays. None was run. The first two would probably land near the step that cancels the
bad-day effect; the third would remove the weekday's shortfall and leave the next refinement.

**Still yours to decide** (unchanged): a few headings and captions in the appendix and the notes say "computed for this revision"; the Atlanta development
series is named by its source in Appendix D.1 and described in the notes' development record.

**Not done.** No review was run on this version.

## Round 8 (after the eighth review, and your request to drop file names)

`response_round8.md` answers the review point by point. What you should know beyond it:

**The paper now concedes the quarterly average to online feedback, with numbers.** ACI aimed at 0.82 holds 0.8 in all
but 0.3% of Run S's quarters with thresholds 1.11 times split conformal's; the certificate has 1.5% at 1.35 times. The
body says "For that purpose feedback is the better tool." Please read Section 4.1's paragraph "What feedback controls,
and at what price" and the Limitations and decide whether you agree with the framing. It is the most consequential new
text, and it is a weaker claim than earlier versions made.

**A new finding carries the other half of the argument.** In the paper's own account of the state's effect, with ACI's
coverage in place of the pooled certificate's: ACI averages 0.800 on each data set and covers 0.775, 0.779 and 0.768
after a badly covered day (intervals exclude its target on all three); with the margin that holds its quarters (0.82) it
covers 0.798, 0.801 and 0.792 there. This is in Table 3 (one row), Section 4.1 and Appendix D.6. It was computed after
the runs and is labelled so.

**An experiment you may want before submitting.** ACI with a stated offset for the state (aim higher on days that
follow a bad one) was not run. It could well keep the quarterly floor and the days after bad days at thresholds
narrower than the certificate's. A reviewer who reads Section 4.1 will think of it. The paper names it nowhere; the
response lists it as not done.

**Figure 5 has a third panel**, the oscillating world of the synthetic study. Every baseline, ACI included, is below 0.9
in all 500 pasts there, and the certificate with known costs in none. It also shows your learned-rate rule (SD-WF)
failing in 83% of pasts; Section 4.2 says so.

**File names are gone from the paper and the notes**, as you asked: scripts, protocol files, output files and result
folders. The hashes' times (15 December 2026) are still stated, without the file names. If you also want the phrase
"in the supplement" trimmed where it now stands alone, say so. The supplement's README keeps the file names, since that
is where a reader looks for them.

**Tables.** Table 2: a row "ACI, aimed at 0.82" replaces the rows for the other arm's weights and for ACI at the
certified level. Table 3: the row for ACI replaces "after good days" (the +0.08 is in the text) and one of the two
shortfall rows (both are in the appendix table).

**Shorter.** 41 pages (was 42); the notes are 13 (was 12). What moved to the notes is listed in the response. The
Impact Statement was shortened to keep it on page 8; check its wording. Sentences that described earlier versions of the
paper ("withdrawn", "changed in this revision") were removed from the appendix. The paragraph on learned-similarity
methods in Appendix E.1 now reads "We do not report the coverage of learned-similarity methods ... our
re-implementations ... did not reproduce the published behaviour of all of them"; as DistMatch's author, check that you
are content with it.

**Still yours to decide.** Four appendix headings say "computed for this revision", which reads oddly in a first
submission ("computed after the runs" would be accurate for three of them). The Atlanta development series is still
named by its source in Appendix D.1, and the notes still describe that series in their development record. The protocol
texts of Runs L and S and the side-by-side table of prior work stay in the appendix.

**Not done.** No review was run on this version.

## Round 7 (after the review of the restructured paper)

`response_round7.md` answers the review point by point. What you should know beyond it:

**A new result that tempers the real-data story, reported as it came out.** The review asked for online baselines on
Run S. ACI, at the nominal level, holds every quarter close to 0.8 (standard deviation 0.008 across quarters, none below
0.75), more tightly than its own days in random order would (0.013). At the certified level it has no quarter below
0.8. So on realised quarterly averages, a feedback rule with a small margin would do as well as the certificate, with
narrower intervals. The paper now says this in Section 4.1 and in the Limitations, and says what the certificate adds:
a level stated before the data, for each threshold, under bounds that can be audited. The abstract's last sentence
changed accordingly. Please read Section 4.1's paragraph "What the baselines show" and decide whether you agree with
its framing; it is the most consequential new text.

**Figure 2.** The right-hand column is now the effective number of scores, computed per score. The day-level number
overstated HopCPT and DistMatch about twofold. Appendix E.1 has a table over eight series. The DistMatch panel still
uses the released threshold 0.1; the table also has 0.5.

**Figure 1.** The grey annotation now gives the share of quarters below 0.75 (17%), with the random-order benchmark in
the caption (one in 28), in place of "51% short", which is true of any rule centred on the level.

**Body.** Table 2 has NexCP and ACI rows (ACI day ahead; the hourly form is in Appendix D). Table 3 has the two
shortfall rows. The simulation of a known state stays as text with its numbers; a compact table for it was tried and
taken out again because it pushed the paper to 43 pages. The body ends a little past the middle of page 8.

**Pages.** 42, down from 43. The appendix lost its map table (now a paragraph), the fifth run's two tables, the
shared-shocks simulation and three short paragraphs, all to the supplementary notes; it regained one proof (the lower
bound on where certification starts) and gained the description of the online baselines and the table for Figure 2.
Further cuts need your decision, because what remains is cited from the body: the protocol texts of Runs L and S
(about a page), the side-by-side table of prior work (about a page), and the audit of learned costs (half a page).

**The development series are named in Appendix D.1** as the review asked: ELEC2, French spot prices, ETTm1 and "the
Atlanta series released by Xu and Xie". The word "solar" does not appear in the paper; the series is identified by its
source. Say so if you would rather not name it at all.

**Not done.** The authors' own code for HopCPT and DistMatch was not run on Run S; Section 2 says the paper does not
evaluate their coverage. No review was run on this version.

## Second pass after the restructure: shorter body, theory tightened, figures placed

No result changed. The only numbers that left the body are ones the appendix still carries (the 61% and 75% of
Figure 2's old caption, the promise 0.73 and margin +0.145 of the stated and certified rules, "293 series") and one
that it does not: "one in six quarters below 0.75" from Figure 1's old caption. Say so if you want that one back.

**Figures.** The water-filling figure is back in the body, in Section 3.2. Figures are numbered in order of appearance,
so it is now **Figure 3**, the four-panel figure on real scores is **Figure 4** and the simulated-pasts figure is
**Figure 5**; both of the last two are on page 7. Figure 2's fifth row now reads "ours" (the words "the last 186 days,
fading to zero" are gone) and the figure is 0.2 in shorter. All seven figure captions and the three body table captions
are shorter; what they dropped is in the text (the rules shown in Figure 4a are now named in Appendix D.3).

**Theory.**
- The old Theorem 3 (converse) and Theorem 4(b) said the same thing with $h=\varepsilon$. They are now one theorem,
  **Theorem 3 (What past is needed)**: (a) enough, (b) needed. The old Theorems 5 to 8 are therefore 4 to 7. The
  appendix proofs and every reference were updated; `renumbering_map.md` has the full list.
- The remark that certified rules cannot adapt is one sentence after Theorem 3. The proof sketch of Theorem 1, the
  text around Theorem 2 and Corollary 2, and the SD-WF rule are tighter; no statement changed.
- A further merge is possible and was not made: Theorem 6(a) (no adaptation without steadiness) follows from Theorem
  3(b) with costs $k\Delta_0$, so it could become a sentence. It would change the part letters that the appendix cites.

**Body length.** The body now ends about three quarters down the left column of page 8 (7.4 pages; 7.65 before this
pass, although Figure 3 came back). Table 1 is a third shorter. The contributions are a paragraph, not a list.
What would take the body to seven pages, and what each would cost: Table 1 to the appendix (about 0.12 page; the audit
results would then be in the body only as the Limitations' summary); Theorem 6 as an informal statement (about 0.07 page);
the paragraph on resampled pasts cut to its two headline numbers (about 0.06 page). I did not make these.

**Appendix.** Unchanged in content apart from the merged theorem's proofs, the shorter captions of its two figures,
and the water-filling figure leaving it. It is 33 pages.

## Restructured version (after round 6): shorter paper, new order, new Figure 2

No result changed. Every number in the new body was either in the round-6 body or comes from the new Figure 2
(540, 186, 61%, 75%) and the new Table 3's caption (451 series, already in the round-6 appendix).

**New order of the body.** 1 Introduction; 2 Related work; 3 Method (3.1 Setup, 3.2 Certificate, 3.3 The past we need,
3.4 Costs); 4 Experiments (4.1 Real series, 4.2 Other experiments); 5 Discussion (5.1 Conclusion, 5.2 Limitations).
The abstract is unchanged.

**Length.** The PDF went from 50 pages to 43. The body ends about halfway down the right column of page 8 (it filled
page 8 before), although it gained a figure and a table. The appendix went from 39 pages to 33; what left it is in
`supplementary_notes.pdf` (11 pages), not deleted.

**What was merged or cut in the body.**
- Related work is now section 2 and written as a lead-in to the method: what each line of prior work lacks for the claim
  studied here, and which section answers it. It absorbed the introduction's paragraphs "Under drift the gap is wide" and
  "Certifying is not estimating". All citations are kept.
- The old sections 2 to 6 are the four subsections of Method. "Learning the costs" and "What a certificate on a real
  series states" are one subsection, Costs: nothing certifies pooling; learned costs (steady drift); stated costs (a real
  series). Theorems 1 to 7, Corollaries 1 to 3 and Definitions 1 to 3 are stated as before.
- Experiments went from six numbered items to four paragraphs under Real series and two under Other experiments. The
  post hoc measurement of the state's effect and the two later runs fixed in advance (traffic, New England) are one
  paragraph with one small table (Table 3). The identity in mean and the resampled pasts are one paragraph.
- Removed as duplicates: the remark "estimation adapts, certification cannot" (now one sentence; Section 2 makes the
  point), the many-targets example, the cycle formula for weights by age alone (the lemma is cited), and numbers that the
  text repeated from Tables 2 and 3.
- The water-filling figure moved to Appendix A; the body's Figure 2 now shows the weights on real data.

**Figure 2 (new): what past each rule uses.** It is drawn from real runs, not from the rules' definitions.
- One electricity client series and one prediction, picked by a rule written in the script: the first series in file
  order with a bad day, at least 740 days in, on which both certificates were issued; its last such day (column 3, day
  1,059). Every rule gets the 540 days before it.
- Split conformal and NexCP are as run in the paper. **HopCPT and DistMatch are our re-implementations**, fitted on the
  same scores (`past_selected.py`; details in Appendix E.1). The caption says so.
- **DistMatch: please check this panel, since it is your method.** The released configuration's match threshold 0.1 is
  used: the query reaches leaves of about 2,000 windows and 227 of the 540 days carry weight. At 0.5, the setting of the
  supplement's earlier re-implementation, every window matches the first pivot and the leaf is the whole past (the
  column `distmatch_thr05` in `past_selected.csv`). If you run DistMatch at another threshold on this kind of data, tell me
  and I will redraw. The supplement's `DistMatchForest` stops with an error at 0.1 (a node that receives no window); the
  script handles that case as the released `tree.py` does and says so.
- HopCPT here uses the forecaster's five features and its forecast as context and a memory of 540 days; trained this
  way it lowers the squared error of the retrieved score by 14% against equal weights. Its weights are spread over the
  whole memory.
- The appendix keeps the earlier statement that coverage numbers from these re-implementations were withdrawn; the
  figure shows which past they draw on and makes no coverage claim for them.

**What left the appendix for the supplementary notes** (`supplementary_notes.pdf`; source `notes.tex`, `sec_notes.tex`):
the second axiom (relative magnitudes: Theorem 9, now N1, with its experiment), the class with random walks, the proof of
the lower bound on where certification starts (its statement stays in Appendix B), the rare-regime simulation, the
development on four other series and the two pilot runs, six further audits of Run L, the earlier table on coverage
given the past (superseded by the account of the state's effect), and the zone-by-zone table of the sixth run.
`renumbering_map.md` lists every number that changed.

**To restore something.** `what-past-do-we-need-icml2027-round6-latex.zip` is the previous source, unchanged. The moved
blocks are verbatim in `sec_notes.tex`; pasting one back into `sec_appendix.tex` restores it with its labels.

**The solar mentions.** The paper no longer names a solar series anywhere. The two mentions from your original text
(one development series, one series in the first pilot run) are now only in the supplementary notes, as part of the
record of what the pipeline was developed on. The paper says "developed on four other public series, which the
supplementary notes list". If you want them out of the notes as well, the notes' section N5 has to go or be reworded.

**Checked for this version.** Clean build from the zip (paper and notes): no undefined reference, no overfull box.
`figures_round6.py`, run from the command line, reproduces the three one-column figures pixel for pixel.
`past_selected.py` was run twice with identical output; its certificate weights are checked inside the script against
the levels stored by Run S's rule file, and its KS statistics against the supplement's function.

**Not done.** No review was run on this version. The round responses (`response_*.md`) cite round-6 numbering.

`response_round6.md` answers the sixth review; the earlier responses are kept unchanged.

## Round 6: the one structural change

- **The diagnosis.** The evidence for the state analysis counted series on the wrong side of a promise. That count mixes
  the certificate's unspent slack with the state's effect, and its standard errors took a series' days as independent. It
  could neither show a promise broken nor tell a kept one from a broken one.
- **The fix.** Measure the terms of the paper's identity. The state's effect is now a paired contrast within each series
  (coverage over all certified days less coverage over bad days, on the pooled threshold), with intervals from a bootstrap
  over 28-day calendar blocks and series (`revision_state_account.py`). Each rule is read against it: what it sets aside,
  the unpaid part, margins, and a parity check.
- **What it shows on three data sets** (Table 16): a bad day lowers the next day's coverage by 0.055, 0.041 and 0.054.
  Ignoring it keeps the promise on average only by slack (+0.010, +0.024, +0.015 after bad days against about +0.08 after
  good days). A stated offset covers it. Certifying it was affordable on 19%, 9% and 0% of bad days.
- **Withdrawn:** "fails on 82 of 293 series (13 significantly)" and "stating wins". The paper now says stating is the
  practical route and Theorem 2 the safeguard where the effect may move and the state is common.
- **A sixth run fixed in advance, with checks that can fail**, on the eight ISO New England load zones (2003-2017). Five of
  seven were met. Not met: Theorem 2 certified no bad day in any zone (C4), which also left one prediction (P3) without a
  number. One deviation: the account script crashed on the empty quantity before printing anything; three guards were
  added, with the hashed original and the diff kept (`isone_deviation.md`).
- **Sufficiency is now a number** (Definition 2, Corollary 2, Table 18): the shortfall of a state relative to a
  refinement. The weekday turns out to be as large an omitted feature as the previous day on traffic and New England.
- **Figures and abstract** (your requests): Figure 1 is now real data (Run S: split conformal against the certificate, by
  quarter); Figure 2 is one column; the abstract is six sentences with no numbers; "data" is singular throughout.
- **Also:** the appendix opens with a one-page map; Table 19 gives the stated offset at other safety factors.

### Decisions that are yours

1. **The New England data** is the GEFCom2017 load data (Hong, Xie and Black 2019), taken from the R package
   `gefcom2017data` on GitHub. It is not DistMatch's data and contains no solar series. If you prefer not to use it, the
   second half of Section 8 item 6 and Appendix E.8 come out, and the paper then has no pre-specified check with power.
2. **A failed check is in the paper.** I think it helps: it shows the checks have teeth, and the paper's reading (certifying
   is rarely affordable) follows from it. It is your call whether Theorem 2 should be presented even more modestly.
3. **Figure 1 compares against split conformal**, whose shortfalls on real data are material (one quarter in six below
   0.75). The certificate's intervals are 1.2 to 1.5 times wider; the caption says "at wider intervals".
4. **The model behind "series truly below"** (normal heterogeneity, variance from two calendar halves) is my choice and is
   labelled as model-based wherever it appears.
5. **Corollary 2 changed form.** Please check its proof (one paragraph, Appendix A).
6. **A new reference** was added and checked: Hong, Xie and Black (2019), International Journal of Forecasting 35(4).
7. **The pre-specification records are self-made**, and the paper now says so in the limitations.
8. **The two original solar mentions** (Atlanta development series, Alabama plant in the second run) are still in.

---

## Round 5: the one structural change

- **The diagnosis.** "Conditioning on a state" did two jobs at once: where the threshold sits, and what may be claimed
  about it. On these data only the second matters (the state-weighted and pooled thresholds cover 0.773 and 0.794 on the
  same bad days). The state's effect on the next day is one more input a certificate can ignore, state, or certify, the
  same choice the paper already makes for drift, dispersion and the label gap.
- **Section 3** now presents the three choices; Theorem 2 is the "certify" option, with per-state dispersion phi_s and
  u_s named; a new Corollary 2 says when coverage given the state is coverage given the past (an (epsilon, eta)-sufficient
  state), with its proof in Appendix A.
- **One rule file, one set of inputs** (`revision_state_menu.py`): pooled (ignore), offset per state lowering the promise
  or raising the level (state), Theorem 2 (certify). Each input is stated for the law it bounds. Every rule pays the weekly
  cycle in its level (stated amplitude times the realised weekday imbalance of its weights): the cycle is paid, not measured.
- **Electricity (Table 16, post hoc).** Ignored: 82 of 293 series below 0.8 after bad days (13 significantly). Stated:
  0.73 on 82% of bad days, 2 below. Certified: 0.60 on 19% of bad days, 1 below. Stating wins on these data.
- **A fifth run fixed in advance, on traffic** (848 sensors from the same public release as the electricity file): the
  protocol, rule file and checks were hashed at 07:31 UTC before any day was scored. All three checks and all three
  predictions held; the last (state not sufficient) only narrowly (0.112 vs 0.116).
- **New simulation** (`revision_state_sim2.py`): the state computed from the scores, persistent shocks, exact truth.
  Ignoring the state fails after bad periods in about 80% of pasts; Theorem 2 in none; stating fails in about 30% when the
  state's effect grows after the burn-in.
- **Removed**: the claims "309 instead of 168" (that came from dropping Run S's label) and "means the same" (that came from
  promising less), and the per-day "days below the promise" statistic.

### Decisions that are yours

1. **The traffic data.** They come from the same public release as the electricity file (Lai et al. 2018,
   github.com/laiguokun/multivariate-time-series-data), not from DistMatch, and solar_AL from that release is not used.
   If you prefer not to use this dataset, Section 8 item 6 and Appendix E.7 can be removed without touching the rest.
2. **The offset rule's convention** (burn-in drop of a 28-day window at the pooled level, times 1.25, rounded up) and the
   cycle amplitude's (half the burn-in's weekday range, times 1.25) are my choices, fixed before the traffic run.
3. **Corollary 2** is a new formal result; please check its proof (one paragraph, Appendix A).
4. **The two original solar mentions** (Atlanta development series, Alabama plant in the second run) are still in.

---

This note is for the authors. `response_round4.md` answers the fourth review; the earlier responses are kept unchanged.

## Round 4: the one structural change

- **Theorem 2 now promises a level per state.** Before, it promised one level in every state, so after a bad day (a fifth
  of days) it could only abstain, and the abstention, not conditioning, made the drop look smaller. Each state's level
  1-alpha_s and water level mu_s are now fixed at a period J0 (the burn-in), and only later periods carry weight. The
  proof runs given F_J0, and the allowance in kappa^2 uses the deterministic bound sigma*mu/kappa. The theorem and the rule
  as run now agree line by line (`revision_state_levels.py`).
- **Claim withdrawn:** "nearly halves the drop within a month" is gone from the abstract's neighbourhood, the
  introduction, Section 8 and Table 1.
- **New claim, from Table 16:** Run S's single promise of 0.8 has 31% of days below it after bad days against 16% after
  good days; a level per state (0.8, and a median 0.70 after bad days) has 17% and 15%. 309 series qualify against 168
  because an observed state costs no label gap. Cost: 53% of good days certified against Run S's 93%.
- **New Table 17, a simulation where the truth is known:** Theorem 2 fails on 0% of pasts (bound 5% per state); a pooled
  certificate at 0.8 fails in the bad state on every past; with broken inputs Theorem 2 fails on 5.7% and 2.1%.
- **Also:** Definition 1 defines validity given a state; the section title says three coverages; the quarters row left
  Table 16; the weekly cycle under state weights is measured (Appendix E.5); one window result moved from item 3 to E.6 to
  keep the body at 8 pages.

### Decisions that are yours

1. **The grid of levels** {0.80, 0.75, ..., 0.60} and the rule "smallest alpha the burn-in's share can pay for" are my
   choices, made after the series were scored. The paper calls the whole reading post hoc.
2. **The cycle is measured, not paid for.** The stated costs do not include the weekly term under state weights; it is
   at most a sixth of the water level, and the paper says so instead of claiming it is covered. A stated cycle allowance
   from the burn-in would close this formally.
3. **"Days covered below the promise"** is a descriptive statistic (a day's 24 scores are noisy); the paper uses it only to
   compare states, never as a failure rate of the claim.
4. **A pre-specified test of Theorem 2 on unused data** (for example, the traffic file of the same public release, which
   no run has touched) remains the strongest next step. None exists in the paper.
5. **Two solar mentions from the original paper** (the Atlanta development series and the Alabama plant in the second
   run) are still in, as flagged in round 3; they are yours to keep or remove.

---

## Round 3: the one structural change

- **New Theorem 2 (certificate given a state).** Past periods are weighted only if they share the target's observable
  state, with the water level fixed in advance; certification happens on the event V ≥ κ²(μ). Proof in Appendix A,
  right after Theorem 1's. All later theorems are renumbered by one.
- **Run on Run S's own series, post hoc.** I recovered the 321 client series from the public file of Lai et al. (2018)
  on GitHub; it reproduces Run S's stored daily coverage to 3×10⁻⁶. Script: `revision_state_certificate.py`, with
  `revision_state_audit.py` for the comparison (Table 16).
- **Result.** 289 series qualify instead of 168. The rule abstains after every bad day. The within-month drop after a
  low day falls from 0.043 to 0.024; what remains is slow drift.
- **Also changed:**
  - Theorem 1(ii)'s wording is precise, and the scope of Proposition 4 is stated.
  - The abstract's rate now carries φ/b.
  - Appendix E.5 has the time-scale reading and no longer says "design for a further run".
  - The body was trimmed to stay at 8 pages.

### Decisions that are yours

1. **The state's threshold** is the 0.88-quantile of the previous 28 days, chosen to sit near Run S's certified level
   (0.889). It was not pre-specified; this is a post-hoc analysis on series already scored, and the paper says so.
2. **μ_s is fixed per series from the burn-in's state frequency**, the same convention as φ and d in Run S. A
   data-dependent μ_s with a grid union would be stricter and cost about 30% more margin.
3. **A pre-specified test of Theorem 2 on unused data** would be the strongest next step; none exists in the paper.

---

## Runs on DistMatch's datasets: removed

At your instruction, the fifth and sixth runs and every mention of the NSRDB solar data are gone from the paper, the
response and the supplement package; the two dataset references were deleted with them.

**Two solar mentions remain, deliberately; please decide.** Both are records of the original submission's own work:
- **Atlanta 2018 solar irradiance (as released by Xu & Xie 2021)** is one of the four development series (Appendix E.1)
  and has a results column in the development table. It comes from the same source as DistMatch's Solar data.
- **An Alabama solar plant (Lai et al. 2018, a different dataset)** is part of the second pre-specified run's reported
  outcome (Appendix E.3).

Deleting either silently would misstate how the pipeline was developed or what a pre-specified run found. If you want the
Atlanta series out, the honest version drops its column and keeps one sentence: "a fourth development series, Atlanta
solar irradiance, is omitted because of concerns about its data". I recommend leaving the Alabama plant as it is.

---

## Round 2: the one structural change

The second review found that, under dependence, the certificate covers a *reference* law while a user wants coverage
*given the past*. The two differ by the next period's own displacement, which the paper never wrote down. The
revision makes it an explicit term:

- **Identity (eq. 1):** coverage given the past = level − mean past displacement + target's own displacement − noise.
- **Theorem 1(ii):** coverage given the past ≥ 1 − α + D₀(u⋆) on the certified event; a stated c₀ lets the rule
  certify coverage given the past. Proof: Appendix A.1, Step 3.
- **Audit (Section 8 item 5, Table 16, Table 1's last row):** on Run S's certified days, coverage given the past is
  0.821 after a day below 0.8; on 24 of 164 series it falls below 0.8. This is new, computed from your per-day files,
  and is the most consequential finding of this round: it says the runs' label (yesterday's mean score) misses a
  persistence in the tail.
- **Proposition 4 (new):** dispersion φ costs exactly a factor φ in sample size in every lower bound.
- **Lemma 5 generalised** to a cycle of any length P; for a week its constants are the ones you used, so no number
  changed.
- **General units:** periods, cycles and per-period rates throughout; days and weeks only as the electricity instance.
- **Notation:** J counts periods everywhere; range term ϖ; martingale Ξ.
- **Appendix F corrected** on how α enters Han et al.'s bound.

The body was cut to keep it at 8 pages. No result was removed, but the experiments section is denser. The round-1
files sent earlier in this conversation can be diffed against these.

### Round 2 decisions that are yours

1. **The audit's state family** (previous period below 0.8; mean of the previous three; place in the cycle) was my
   choice, made before computing. It is natural but not pre-specified.
2. **"About 5%" noise baseline:** a Monte Carlo estimate (4.7–4.8% depending on the random stream), so I rounded it.
3. **The abstract now reports the audit's negative finding.** I judged it better that a reviewer reads it from you.
4. **One correction to round 1's text:** Section 6 had said the menu values (0.047 at 3×10⁻⁴) use q̄ = 1. They are the
   no-allowance values, where q̄ = α + μ; the pre-specified run used ς = 0.05 and q̄ = 1. Section 6 and Remark 3 now say
   this.

### Round 2: please verify

- **Proposition 4's proof.** It reduces the repeated-draw worlds to the period model with b/φ scores. The claim that
  Proposition 10(iii) attains the rate from above is qualified to small drift; check you agree.
- **Theorem 1(ii)** uses only that G_J is nondecreasing and that the threshold lies above u⋆ on the good event.

---

# Round 1 notes (unchanged)

## The one structural change

The old Theorem 1 was about whole score laws in Kolmogorov distance, for scores that depend on the past only through
a regime. The identity the paper is built on (coverage = level − displacement − noise) is about something narrower:
a weighted mean, at one threshold. Real data only satisfy the narrow version. So:

- **New Theorem 1** (`sec_theory.tex`; proof in Appendix A.1). Periods of dependent scores as observations; a
  displacement budget at the target's threshold, used only through two weighted means; a dispersion bound within
  periods. Fixed weights; margin = mean cost + a noise radius (the smaller of a sub-Gaussian radius and Bernstein's).
- **Old Theorem 1 is now Theorem 7** in Appendix A.2, statement and proof unchanged, with its two assumptions. Every
  `\ref{thm:cert}` in the appendix still points to it, so no proof downstream was touched.
- **Corollary 1** is restated for the new theorem and re-proved. Part (b) gives exactly the constants of your
  Propositions 1, 9 and 11, so Table 13 (the menu) and every rule you ran are unchanged.
- **Relative magnitudes** (old Theorem 5) moved to Appendix B.1 as Theorem 8, statement unchanged.
- Body theorem numbers are now: 1 certificate, 2 converse, 3 what past is needed, 4 resolution, 5 steady drift,
  6 lower bounds under drift.

## Files

| File | Status |
|---|---|
| `main.tex` | New abstract; `array` package added; impact statement mentions audits. |
| `sec_intro.tex`, `sec_theory.tex`, `sec_rest.tex` | Rewritten. Body is 8 pages; the conclusion ends on page 8. |
| `sec_appendix.tex` | Edited, not rewritten: new A.1 (proof, Remarks 2–3, proof of Corollary 1); A.2 holds the old theorem; B.1 holds relative magnitudes; a dictionary table opens Appendix C; new paragraphs and Tables 5 and 11 in D and E; new Appendix F. "Registered" is "pre-specified" throughout. |
| `tab_syn_body.tex`, `tab_real_body.tex` | The five re-implemented learned-similarity rows are removed. The originals are in the additions archive under `removed_rows/`. |
| `tab_thr_body.tex`, `tab_rates_body.tex` | New, written by the revision scripts. |
| `fig_waterfill.pdf` | Redrawn with Theorem 1's constant (water level 0.026, 2,591 scores). |
| `fig_evidence.pdf`, `fig_readings.pdf` | Replace `fig_calc.pdf` and `fig_checks.pdf`. Same eight panels from the same result files; the injected-drift panel moved to the body and the distance profile to the appendix. |
| `refs.tex` | `\small` removed. Entries unchanged. |

## New numbers, and where they come from

All were computed for this revision and are labelled so in the paper. The scripts and their outputs are in the
additions archive. Before packaging, each was run once more as a standalone program: the three analysis scripts
reproduced their packaged outputs byte for byte, and the figure script reproduced the three figures pixel for pixel.

- **Table 5** (`revision_threshold_costs.py`): the certificate with known costs on your five synthetic scenarios,
  500 new pasts each, written independently of `whatpast_experiments.py`. Its first row reproduces your WF row.
- **Table 11 and the clustering paragraph** (`revision_audits.py`): read from your `results/confirm3`,
  `results/confirm4` and `results/stated/dev_profile.csv`. Nothing was re-run.
- **Remark 3** (same script): the menu at confidence δ/T.
- **Direct check of Theorem 1** (`revision_general_check.py`).
- I also recomputed D1, D3 and E1 of the fourth run from the 311 daily files, and Table 13 from its formulas. Both
  match the paper.

## Decisions I made that are yours to confirm

1. **Withdrawing the learned-similarity rows.** The reviewer's point was that EnbPI at 0.65 coverage signals a broken
   re-implementation. I removed the rows and explained why (Appendix D.1). Reverting is a copy of two files.
2. **Run L / Run S** as names in the body for the third and fourth runs. The appendix keeps "third" and "fourth" and
   says so at the top of Appendix E.
3. **"Written minutes before launch"** is now in the body. It is taken from your READMEs (07:30:14 against 07:30:24
   for the fourth run; 15:22:31 against 15:24:08 for the third).
4. **The audit of Run L** says in the body that the learned drift costs were too low on three of nine series and that
   the level held through the label allowance. This is the weakest spot in the evidence and I judged it better said
   by you than found by a reviewer.
5. **The rate is no longer claimed as new**; the one-sided theory is. See Appendix F.

## What I could not do

- **No new real-data runs.** The raw series are not in the supplement, and your README says no unused data remained.
  The window part of the calculus therefore still has no pre-specified test on real sequences; the paper now says so.
- **Baselines through their authors' code** were not run.
- **The original supplement is untouched.** Its README, protocols and code comments still say "registered" and use
  the theorem, table and figure numbers of earlier versions (the old Theorem 1 is now Theorem 7; tables and figures
  were renumbered). The protocols are hashed records and should stay as
  they are; the README needs a line that maps old numbers to new ones, or the same edits as the paper.
- **Theorem 5(ii)** keeps its probability 1 − 3δ/2. It is valid as stated; I did not try to tighten it.
- **The reference list is still hand-set**, not produced by `icml2027.bst`. Check the call for papers.
- **Registry check of the references.** Crossref and arXiv were unreachable from my workspace. I confirmed eleven
  references by web search, including every 2026 preprint.

## Please verify before submitting

- **The comparison with Han et al., Liang et al. and Halkiewicz** (Section 7, Appendix F, Table 19). I worked from an
  automatic account of each paper's full text, not the PDFs themselves. The facts I relied on are the rows of
  Table 19: Han et al. bound a two-sided error with probability 1−δ for independent data and give no lower bound;
  Liang et al. bound Σ E|cov_t − (1−α)| with rate √T + KS_T^{1/3} T^{2/3} and a matching minimax lower bound;
  Halkiewicz's bound is marginal and two-sided, with a two-point lower bound and a remark that the interval is not a
  guaranteed 1−α set. Check each row against the papers.
- **The new proof** in Appendix A.1. It is half a page and uses only the two exponential bounds you already use.
- **Table 1's audit column** against your own records.

## One correction to my earlier review

I flagged the Opoku and Banahene reference for a title mismatch. That was wrong: the title you cite is the current
arXiv version's (v3). The listing I saw was v1. No change was needed.
