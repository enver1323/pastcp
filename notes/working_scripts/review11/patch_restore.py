def patch(p, pairs):
    s = open(p).read()
    for old, new in pairs:
        assert s.count(old) == 1, (p, s.count(old), old[:70])
        s = s.replace(old, new)
    open(p, "w").write(s)
R = "/home/claude/revised/"
patch(R + "sec_theory.tex", [
 (r"""in every world that meets Assumption~\ref{as:budget}.""",
  r"""in every world that meets Assumption~\ref{as:budget} ($\delta+\eta$ if the budget fails with probability $\eta$)."""),
 (r"""It concerns one threshold in the tail, where a shift of
the scores moves a law least. And the proof uses it only""",
  r"""It concerns one threshold in the tail, where a shift of
the scores moves a law least (for a Gaussian shift, $2.3$ times less at the $0.9$-quantile). And the proof uses it only"""),
 (r"""conditions: a period's scores share shocks, one period's errors predict the next's, and cycles and seasons return.""",
  r"""conditions: a period's scores share shocks (on our development series, miss counts are $2.4$ to $14$ times as dispersed
as for independent scores), one period's errors predict the next's, and cycles and seasons return."""),
 (r"""\emph{what is needed is about $\alpha L/\varepsilon^2$ observations within cost $\varepsilon$}. Dispersion is priced as charged:""",
  r"""\emph{what is needed is about $\alpha L/\varepsilon^2$ observations within cost $\varepsilon$}. Older or less
similar observations help only through $V$. Dispersion is priced as charged:"""),
 (r"""is a difference of two mean coverages, which data estimates, so sufficiency can be refuted, never verified.""",
  r"""is a difference of two mean coverages, which data estimates, so sufficiency can be refuted, never verified. Several
targets at once, and weights that depend on a known regime, are in Appendix~\ref{app:cert}."""),
])
patch(R + "sec_rest.tex", [
 (r"""level. Its $\phi$ and $d$ were stated from later days of the same series: a test of transfer, not of deployment.""",
  r"""level. Its $\phi$ and $d$ were stated from later days of the same series: a test of transfer, not of deployment
(stated forward in time after the run, coverage on the six long series was $0.87$--$0.89$)."""),
])
patch(R + "sec_appendix.tex", [
 (r"""they are used on: the run tests whether stated bounds transfer between disjoint stretches of a series, not a deployment
forward in time. No selection is involved""",
  r"""they are used on: the run tests whether stated bounds transfer between disjoint stretches of a series, not a deployment
forward in time. With bounds a user at the time could have stated (each series' largest plug-in over its first 1{,}096
evaluation days, frozen; computed after the run, supplementary notes), the rule certifies 66--100\% of the later days of
the six long series at $\alpha=0.2$, at coverage $0.873$--$0.891$; Run~S states its bounds forward by design. No
selection is involved"""),
 (r"""targets, about 7\% and 20\% here (Remark~\ref{rem:inhand}).""", r"""targets, about 7\% and 18--20\% here (Remark~\ref{rem:inhand})."""),
])
print("ok")
