def patch(p, pairs):
    s = open(p).read()
    for old, new in pairs:
        assert s.count(old) == 1, (p, s.count(old), old[:70])
        s = s.replace(old, new)
    open(p, "w").write(s)

R = "/home/claude/revised/"
patch(R + "sec_intro.tex", [
 (r"""how far the threshold computed from the past in hand can fall short, or how much past it takes to say so. This is our starting point. In Section~\ref{sec:cert} the weights are not a recipe but a consequence,""",
  r"""how far the threshold computed from the past in hand can fall short, or how much past it takes to say so. In Section~\ref{sec:cert} the weights are not a recipe but a consequence,"""),
])
patch(R + "sec_theory.tex", [
 # Theorem 1(i)
 (r"""in every world that meets Assumption~\ref{as:budget}, and fails with probability at most $\delta+\eta$ where the budget
fails with probability $\eta$.""",
  r"""in every world that meets Assumption~\ref{as:budget} ($\delta+\eta$ if the budget fails with probability $\eta$)."""),
 # after Theorem 2
 (r"""times larger (Theorem~\ref{thm:count}), hence a lower level. As in Theorem~\ref{thm:main} the costs enter only through
weighted means, so what the past says beyond the state about past periods is paid on average, by an allowance, as the
rule we run does (Appendix~\ref{app:cert}). The bound is joint with the state: given a state of probability $\pi$ that is read off the
scores, it is $\delta/(K\pi)$ (Remark~\ref{rem:inhand}). Stating is cheaper; certifying is safer when the state's effect can move
after $J_0$.""",
  r"""times larger (Theorem~\ref{thm:count}), hence a lower level. As in Theorem~\ref{thm:main} costs enter through weighted
means, so what the past says beyond the state is paid on average, by an allowance (Appendix~\ref{app:cert}). The bound is
joint with the state: given a state of probability $\pi$ read off the scores it is $\delta/(K\pi)$
(Remark~\ref{rem:inhand}). Stating is cheaper; certifying is safer when the state's effect can move after $J_0$."""),
 # Corollary 3
 (r"""(i) Drift at rate $\Delta$, $c_k=k\Delta$, with a history of at least $\varepsilon^\ast/\Delta$ steps and
$\delta\le\tfrac1{16}$: $\varepsilon^\ast\asymp(\alpha L\Delta)^{1/3}$, and only the last $\varepsilon^\ast/\Delta$ steps
count; a shorter history of $J$ steps gives $\varepsilon^\ast\asymp\sqrt{\alpha L/J}$. (ii) First visit, nearest
observation at cost $c_{\min}$: at $P_0$ every valid rule over-covers by $\tfrac23\min(c_{\min},\alpha/2)$ with
probability $1-\delta$.""",
  r"""(i) Drift at rate $\Delta$, $c_k=k\Delta$, over a history of at least $\varepsilon^\ast/\Delta$ steps, for
$\delta\le\tfrac1{16}$: $\varepsilon^\ast\asymp(\alpha L\Delta)^{1/3}$, and only the last $\varepsilon^\ast/\Delta$ steps
count. (ii) First visit, nearest observation at cost $c_{\min}$: at $P_0$ every valid rule over-covers by
$\tfrac23\min(c_{\min},\alpha/2)$ with probability $1-\delta$."""),
 # the variance allowance, by name
 (r"""(when $\varsigma>0$: $\bar q=1$, and
$\alpha+\mu$ grows by $e'=\varsigma\lVert w^2\rVert_2/\lVert w\rVert_2^2$ in its dispersion term), and the""",
  r"""(when $\varsigma>0$, with $\bar q=1$ and the variance
allowance $e'$ of Proposition~\ref{prop:avg}), and the"""),
 # a detail of Assumption 1
 (r"""It concerns one threshold in the tail, where a shift of
the scores moves a law least (for a Gaussian shift, $2.3$ times less at the $0.9$-quantile). And the proof uses it only""",
  r"""It concerns one threshold in the tail, where a shift of
the scores moves a law least. And the proof uses it only"""),
])
patch(R + "sec_rest.tex", [
 (r"""quarters below $0.8$ (\%; Run~L: 216 quarters of nine regional series; Run~S: 1{,}566 of 168 client series, and for
the drift$/10$ row its own 1{,}680). $\uparrow$: at the certified level. Pre-specified: Run~S's first two rows; NexCP
and ACI (one threshold a day) were computed after the runs, on Run~S only (--; Run~L's hourly ACI and DtACI:
Table~\ref{tab:confirm3}).}""",
  r"""quarters below $0.8$ (\%; Run~L: 216 quarters of nine regional series; Run~S: 1{,}566 of 168 client series, 1{,}680
for drift$/10$). $\uparrow$: at the certified level. Pre-specified: Run~S's first two rows; NexCP and ACI (one
threshold a day, Run~S only) were computed after the runs.}"""),
 (r"""$1.5$\% of the quarters are below $0.8$ (the same on the 78\% of certified days whose window lies after the burn-in).
The prediction held: the certificate that states a tenth of the drift is below $0.8$ in $11.9$\% of its quarters, and
in $12.5$\% of the same ones.""",
  r"""$1.5$\% of the quarters are below $0.8$ (the same on the 78\% of certified days whose window lies after the burn-in).
The prediction held: the certificate that states a tenth of the drift is below $0.8$ in $12.5$\% of the same quarters."""),
 (r"""certificate has $1.5$\%, the lowest at $0.52$, at $1.35$ times (Table~\ref{tab:acitargets}). For that purpose feedback
is the better tool. The certificate promises something else: a level that follows from bounds stated before the data,
where $0.82$ was found on these quarters, and that holds for the threshold in hand. An average over time says nothing
of a given kind of day (next paragraph), nor of a past in which the law outruns feedback (Section~\ref{sec:other}). At the certified level the other rules keep $0.8$ as the""",
  r"""certificate has $1.5$\%, the lowest at $0.52$, at $1.35$ times (Table~\ref{tab:acitargets}). For that purpose feedback
is the better tool. The certificate promises something else: a level that follows from bounds stated before the data,
where $0.82$ was found on these quarters, and that holds for the threshold in hand, whatever the kind of day and
however fast the law moves (Section~\ref{sec:other}). At the certified level the other rules keep $0.8$ as the"""),
 (r"""effect was rarely affordable. Where an average over time is enough, online feedback is the better tool: aimed at $0.82$ it held $0.8$ with
thresholds a tenth above nominal, where the certificate's are a third above; and a state's effect can be removed on
average without a certificate.""",
  r"""effect was rarely affordable. Where an average over time is enough, online feedback is the better tool, at a third of
the certificate's extra width, and a state's effect can be removed on average without a certificate."""),
])
print("trimmed")
