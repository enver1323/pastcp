def patch(p, pairs):
    s = open(p).read()
    for old, new in pairs:
        assert s.count(old) == 1, (p, s.count(old), old[:70])
        s = s.replace(old, new)
    open(p, "w").write(s)
R = "/home/claude/revised/"
patch(R + "sec_intro.tex", [
 (r"""the ones that certify a level at the smallest margin our bound allows, and a state enters only where its effect is stated or certified
(Theorem~\ref{thm:state}).""",
  r"""the ones that certify a level at the smallest margin our bound allows."""),
 (r"""drift as a stated budget at one threshold, the analogue of the total-variation terms of \citet{barber2023}; it is for
one target, and uniformity over time would need confidence sequences \citep{howard2021}.""",
  r"""drift as a stated budget at one threshold, the analogue of the total-variation terms of \citet{barber2023}, for one
target at a time (Remark~\ref{rem:many})."""),
 (r"""level where a certificate a tenth as cautious did not; feedback holds a quarterly average at a quarter of the margin;
and the effect of a badly covered day, $0.04$ to $0.055$ under a pooled threshold, is removed on average by rules
that use that state, by feedback at one step size only, while none removes the weekday's.""",
  r"""level where a certificate a tenth as cautious did not; feedback holds a quarterly average at a quarter of the margin;
and a badly covered day's effect, $0.04$ to $0.055$ under a pooled threshold, is removed on average by rules that use
that state, by feedback at one step size only, while none removes the weekday's."""),
])
patch(R + "sec_theory.tex", [
 (r"""continuous CDF that does not depend on the data, with $(1-\alpha)$-quantile $\us$. The rule does not know $\Fs$, or it
would output $\us$; the user states only how far the past may lie from it. Between the two lies \emph{coverage given a
state}, whose reference is the next period's law given an observable \emph{state} $s_{J+1}$.""",
  r"""continuous CDF that does not depend on the data, with $(1-\alpha)$-quantile $\us$. The rule does not know $\Fs$; the
user states only how far the past may lie from it. Between the two lies \emph{coverage given a state}, whose reference
is the next period's law given an observable \emph{state} $s_{J+1}$."""),
 (r"""Real scores meet none of the textbook
conditions: a period's scores share shocks (on our development series, miss counts are $2.4$ to $14$ times as dispersed
as for independent scores), one period's errors predict the next's, and cycles and seasons return.""",
  r"""Real scores meet none of the textbook
conditions: a period's scores share shocks, one period's errors predict the next's, and cycles and seasons return."""),
 (r"""(iii) \emph{The cycle}: a period lies within $g$ of its cycle, which averages to at most
$g\sum_p\lvert W_p/W-1/P\rvert$, with $W_p$ the weight on place $p$ of the cycle. For weights that depend on age alone
this is small (Lemma~\ref{lem:cycle}), and Runs~L and~S paid no separate term for it (Table~\ref{tab:inputs}, Appendix~\ref{app:dep}); where
weights follow a state it is computed from the realised weights and paid in the level.""",
  r"""(iii) \emph{The cycle}: a period lies within $g$ of its cycle. On weighted average this is small for weights that
depend on age alone (Lemma~\ref{lem:cycle}), and Runs~L and~S paid no separate term for it (Table~\ref{tab:inputs});
where weights follow a state it is paid in the level, from the realised weights (Appendix~\ref{app:cert})."""),
 (r"""allowance $\varsigma=0.05$ & other dependence, cycle & cycle at most $0.0014$ of the $0.004$ paid in the level and $0.0022$ of the $0.005$ in the variance; other dependence not audited\\""",
  r"""allowance $\varsigma=0.05$ & other dependence, cycle & cycle inside both allowances (at most 37\% and 48\% of them); other dependence not audited\\"""),
 (r"""\emph{what is needed is about $\alpha L/\varepsilon^2$ observations within cost $\varepsilon$}. Older or
less similar observations help only through $V$. Dispersion is priced as charged:""",
  r"""\emph{what is needed is about $\alpha L/\varepsilon^2$ observations within cost $\varepsilon$}. Dispersion is priced as charged:"""),
 (r"""Theorem~\ref{thm:main}(ii) with $c_0=\varepsilon$. So the three choices recur at each refinement: ignore the shortfall,
state it (promise $\varepsilon$ less), or certify it (refine the state, at Theorem~\ref{thm:count}'s price). A shortfall
is a difference of two mean coverages, which data estimates, so sufficiency can be refuted, never verified. Several
targets at once, and weights that depend on a known regime, are in Appendix~\ref{app:cert}.""",
  r"""Theorem~\ref{thm:main}(ii) with $c_0=\varepsilon$. So the three choices recur at each refinement: ignore the shortfall,
state it (promise $\varepsilon$ less), or certify it (refine the state, at Theorem~\ref{thm:count}'s price). A shortfall
is a difference of two mean coverages, which data estimates, so sufficiency can be refuted, never verified."""),
])
patch(R + "sec_rest.tex", [
 (r"""three checks on mean coverage and on flagged days (days with significantly too few scores covered), and for""",
  r"""three checks on mean coverage and on flagged days (too few scores covered), and for"""),
 (r"""reverses, as under the oscillation, where no rule that can be run holds. The guard of Proposition~\ref{prop:guard}
abstains there, but with days as periods it misses reversals faster than its blocks: at a peak, 48\% of pasts fail
with no diagnostic firing (Table~\ref{tab:reversal}).""",
  r"""reverses, as under the oscillation, where no rule that can be run holds. The guard of Proposition~\ref{prop:guard}
abstains there, but with days as periods it misses faster reversals: at a peak, 48\% of pasts fail with no diagnostic
firing (Table~\ref{tab:reversal})."""),
 (r"""the pooled threshold (95\% interval); coverage after a bad and a good day for the pooled rule, whose level is raised,
and for uncertified rules aimed at $0.8$ that use the state (computed after the runs); what a stated offset left
unpaid; and the shortfall (Definition~\ref{def:suff}) of good days relative to the weekday.}""",
  r"""the pooled threshold (95\% interval); coverage after a bad and a good day for the pooled rule, whose level is raised,
and for uncertified rules aimed at $0.8$ (computed after the runs); what a stated offset left unpaid; and the
shortfall (Definition~\ref{def:suff}) of good days relative to the weekday.}"""),
])
print("ok")
