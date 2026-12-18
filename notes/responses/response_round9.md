# Response to the ninth review

The review asked for one thing before acceptance: the claim that online feedback "covers below its target on the days
after a badly covered one" holds at the step size we ran and at no other. The reviewer is right, and we reproduce the
numbers exactly.

## What was wrong underneath

For three rounds the real-data section tried to show a place where the certificate beats feedback, and each example
turned out to rest on one choice: first the yardstick, now the step size. The mistake was the question. Feedback is not
one rule. It is a family indexed by its step, and its guarantee, an average over time, holds at every step. So the paper
now reports the family, and separates three things a rule can do with a state:

1. **Pool across it.** Then a bad day costs 0.04 to 0.055 of coverage on the next day. That is the state's effect, and
   it belongs to pooling, not to the data.
2. **Use it, without a promise.** A window calibrated within the state, or feedback at the right step, removes the
   effect on average. These rules are centred on their target, so none says what level holds.
3. **Put it in a level known in advance.** A stated offset, or Theorem 2.

The certificate's contribution is the third and only the third. The abstract, the contributions, Section 4.1, Table 3,
the Limitations and Appendix D.6 now say so.

## 1. The step size (main concern)

`revision_feedback.py` in the supplement now runs ACI at steps 0.005, 0.01, 0.02 and 0.05, and a 28-day window within
the target's state, through the paper's own account on all three data sets. Coverage after a bad day / after a good day:

| Rule | Electricity | Traffic | New England |
|---|---|---|---|
| Pooled certificate (level raised, state ignored) | 0.810 / 0.879 | 0.824 / 0.876 | 0.815 / 0.878 |
| ACI, step 0.005 | 0.775 / 0.806 | 0.779 / 0.807 | 0.768 / 0.805 |
| ACI, step 0.01 | 0.807 / 0.799 | 0.803 / 0.800 | 0.804 / 0.799 |
| ACI, step 0.02 | 0.849 / 0.788 | 0.840 / 0.790 | 0.853 / 0.791 |
| ACI, step 0.05 | 0.899 / 0.776 | 0.896 / 0.774 | 0.901 / 0.783 |
| 28 days within the state | 0.797 / 0.800 | 0.795 / 0.797 | 0.800 / 0.799 |

The electricity and New England rows match the reviewer's check within 0.001; traffic, which the reviewer did not run,
behaves the same way.

**Why.** ACI's update raises the next day's level by the step times yesterday's excess misses. It is therefore an
offset for the bad-day state that is linear in those misses, with the step as its slope: too flat at 0.005, about right
at 0.01, too steep beyond, where the days after good days pay. The lag-one autocorrelation of ACI's daily coverage on
Run S says the same: +0.15, +0.03, −0.13 and −0.46 at the four steps. One step cancels the persistence of misses, and
the guarantee does not say which. This is the claim the reviewer suggested, and it is the one the paper now makes.

**What changed in the text.**
- Abstract, last two sentences: the certified thresholds kept a level announced before the data was seen, at wider
  intervals than feedback needs for an average over time; rules that use a state, feedback among them, can remove its
  effect on average, and none says in advance what level holds.
- Contribution (3) and Section 4.1: the sentence "about half of it remains under feedback" is gone. The paragraph now
  reads: the effect is the price of pooling across the state; a window within the state and ACI at step 0.01 are on
  target in both states; at 0.005 ACI covers 0.77 to 0.78 after bad days and at 0.02 it covers 0.79 after good ones.
- Table 3 shows coverage after a bad and a good day for the five rules above (step 0.05 is in the appendix table).
- Appendix D.6 has a new table with intervals, and the price of a larger step: steadier quarters (standard deviation
  0.005 at 0.01 against 0.008 at 0.005) and an unbounded threshold on 0.2%, 1.2% and 8.6% of days at 0.01, 0.02 and 0.05.

## 2. A window within the state

Reported as the reviewer asked (last row above, Table 3 and the appendix table). It removes the state's effect on
average with no margin. The paper draws the reviewer's conclusion: handling the state is cheap, and that is not what the
certificate is for.

## 3. Table 3's feedback row

The row that set ACI at the nominal target beside a rule with a margin is gone. Each rule now shows its own coverage
after bad and after good days, so the comparison is within a rule. The weekday rows are shortfalls, which do not depend
on a margin.

## 4. Figure 5(c)

The rows are relabelled "WF, true costs" and "SD-WF, learned". Section 4.2 says that under the oscillation the true
costs mean the phase, and that no rule that can be run holds there.

## 5. Stale pointer

Section 3.4 now points to Appendix D.6 for the normal approximation's 14%.

## Question 1: a state feedback cannot see

This turned out to be the stronger evidence, as the reviewer guessed. Shortfall of good days relative to the weekday
(mean coverage less coverage on the worst weekday; no margin enters):

| Rule | Electricity | Traffic | New England |
|---|---|---|---|
| Pooled certificate | 0.017 | 0.055 | 0.048 |
| ACI, step 0.005 | 0.021 | 0.077 | 0.064 |
| ACI, step 0.01 | 0.023 | 0.090 | 0.074 |
| ACI, step 0.02 | 0.025 | 0.121 | 0.090 |
| 28 days within the state | 0.022 | 0.074 | 0.059 |

No step removes it, and it grows with the step, because a faster step chases the week one day late. At the step that
cancels the bad-day effect, ACI covers 0.78, 0.71 and 0.73 on its worst weekday after good days.

We report the same for our own rule. The pooled certificate's margin kept its worst weekday at 0.86, 0.82 and 0.83 after
good days, and did not after bad days (0.79, 0.73, 0.76). The certificates claim a day drawn from the week, so this is
outside their claim, and the paper says that only their margins, not their claim, covered it.

## Question 2: is the practical claim "a level derived before the data, at a known price"?

Yes. The Limitations now read: where an average over time is enough, feedback is the better tool; a state's effect can
be removed on average without a certificate; what the certificate adds is a level known in advance, at thresholds a
third above nominal against a tenth.

## Carried limitations

Unchanged and still stated: bounds that cannot be verified, a state chosen after Run S, our own records, electricity
and traffic only.

## Shorter, and the page limit

- The paper stays at 41 pages. The main text ends on page 8; the Impact Statement, restored to its original wording,
  starts there and runs onto page 9.
- Body: the simulated state is one sentence of Section 4.1 instead of a paragraph; three statements that appeared twice
  were removed (the identity's reading in Section 3.1, the abstention rule in Section 3.2, the "modest extension"
  sentence in the contributions).
- Appendix to the notes (14 pages, was 13): the table of costs at the threshold. Several appendix passages were
  tightened; each keeps its headline number.

## Not done

- ACI with a step chosen on a burn-in, DtACI, and a rule calibrated within weekdays. The paper names the last as the
  next refinement and does not run it.
- The hourly form of ACI in the account.
- No new review was run on this version.
