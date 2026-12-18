import sys
p = "/home/claude/revised/sec_theory.tex"; s = open(p).read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:70])
    s = s.replace(old, new)

# Theorem 1(i): what a budget that can fail costs
rep(r"""(i) $\PP\bigl(\cB_w,\ \Fs(\hat q_w)<1-\alpha\bigr)\le\delta$; in particular the rule is $(\alpha,\delta)$-valid for $\Fs$
in every world that meets Assumption~\ref{as:budget}.""",
r"""(i) $\PP\bigl(\cB_w,\ \Fs(\hat q_w)<1-\alpha\bigr)\le\delta$; in particular the rule is $(\alpha,\delta)$-valid for $\Fs$
in every world that meets Assumption~\ref{as:budget}, and fails with probability at most $\delta+\eta$ where the budget
fails with probability $\eta$.""")

# after Theorem 2: averages, and the bound is joint with the state
rep(r"""Only the state's own periods carry weight, so a state seen in a share $\pi$ of periods has a margin about $\pi^{-1/3}$
times larger (Theorem~\ref{thm:count}), hence a lower level. Stating is cheaper; certifying is safer when the state's
effect can move after $J_0$.""",
r"""Only the state's own periods carry weight, so a state seen in a share $\pi$ of periods has a margin about $\pi^{-1/3}$
times larger (Theorem~\ref{thm:count}), hence a lower level. As in Theorem~\ref{thm:main} the costs enter only through
weighted means, so what the past says beyond the state about past periods is paid on average, by an allowance, as the
rule we run does (Appendix~\ref{app:cert}). The bound is joint with the state: given a state read off the scores it is
$\delta/(K\pi)$ (Remark~\ref{rem:inhand}). Stating is cheaper; certifying is safer when the state's effect can move
after $J_0$.""")

# Theorem 3(b): the binary divergence in place of Pinsker's inequality
rep(r"""(b) \emph{Needed.} If
$\varepsilon\le\alpha/2$ and $V(\varepsilon)\le\alpha(1-\alpha)/4$, every rule valid over $\cC_c$ over-covers by
$\tfrac23\varepsilon$ at $P_0$ with probability at least $\tfrac12-\delta$:
$P_0\bigl(\Fs(\hat q)\ge1-\alpha+\tfrac23\varepsilon\bigr)\ge\tfrac12-\delta$.""",
r"""(b) \emph{Needed.} Let $L_\delta=\log\{1/(4\delta(1-\delta))\}$, at least $L/2$ for $\delta\le\tfrac1{16}$. If
$\varepsilon\le\alpha/2$ and $V(\varepsilon)\le\tfrac14\alpha(1-\alpha)L_\delta$, every rule valid over $\cC_c$
over-covers by $\tfrac23\varepsilon$ at $P_0$ with probability at least $\tfrac12$:
$P_0\bigl(\Fs(\hat q)\ge1-\alpha+\tfrac23\varepsilon\bigr)\ge\tfrac12$; and with probability at least $\tfrac12-\delta$ if
$V(\varepsilon)\le\tfrac14\alpha(1-\alpha)$.""")

rep(r"""Up to constants and $L$, the certifiable error $\varepsilon^\ast$ thus solves
$V(\varepsilon^\ast)\asymp\alpha$; and since $N(\varepsilon/2)\varepsilon^2/4\le V(\varepsilon)\le
N(\varepsilon)\varepsilon^2$, with $N(\varepsilon)$ the number of past observations within cost $\varepsilon$,
\emph{what is needed is about $\alpha/\varepsilon^2$ observations within cost $\varepsilon$}. Older or less similar
observations help only through $V$. Dispersion is priced exactly: over periods with dispersion up to $\phi$, every lower
bound here and in Section~\ref{sec:learn} holds with $b/\phi$ for $b$ (Proposition~\ref{prop:displb}).""",
r"""The two parts share their dependence on the confidence: up to constants, for $\delta\le\tfrac1{16}$, the certifiable
error $\varepsilon^\ast$ solves $V(\varepsilon^\ast)\asymp\alpha L$; and since $N(\varepsilon/2)\varepsilon^2/4\le
V(\varepsilon)\le N(\varepsilon)\varepsilon^2$, with $N(\varepsilon)$ the number of past observations within cost
$\varepsilon$, \emph{what is needed is about $\alpha L/\varepsilon^2$ observations within cost $\varepsilon$}. Older or
less similar observations help only through $V$. Dispersion is priced as charged: over periods with dispersion up to
$\phi$, for $\phi$ dividing $b$, every lower bound here and in Section~\ref{sec:learn} holds with $b/\phi$ for $b$
(Proposition~\ref{prop:displb}).""")

# Corollary 3: the regime and the probability
rep(r"""\begin{corollary}[Rates]\label{cor:rates}
(i) Drift at rate $\Delta$, $c_k=k\Delta$: $\varepsilon^\ast\asymp(\alpha\Delta)^{1/3}$, and only the last
$\varepsilon^\ast/\Delta$ steps count. (ii) First visit, nearest observation at cost $c_{\min}$: every valid rule
over-covers by $\tfrac23\min(c_{\min},\alpha/2)$.
\end{corollary}""",
r"""\begin{corollary}[Rates]\label{cor:rates}
(i) Drift at rate $\Delta$, $c_k=k\Delta$, with a history of at least $\varepsilon^\ast/\Delta$ steps and
$\delta\le\tfrac1{16}$: $\varepsilon^\ast\asymp(\alpha L\Delta)^{1/3}$, and only the last $\varepsilon^\ast/\Delta$ steps
count; a shorter history of $J$ steps gives $\varepsilon^\ast\asymp\sqrt{\alpha L/J}$. (ii) First visit, nearest
observation at cost $c_{\min}$: at $P_0$ every valid rule over-covers by $\tfrac23\min(c_{\min},\alpha/2)$ with
probability $1-\delta$.
\end{corollary}""")

# Theorem 4: the family's range
rep(r"""For every $\tau\le\tau_b$ with
$P_\tau\in\cC$, every rule honest over $\cC$ satisfies""",
r"""For every $\tau\le\min\{\tau_b,\alpha/2\}$ with
$P_\tau\in\cC$, every rule honest over $\cC$ satisfies""")

# Theorem 5(ii): the grid must reach the rate bound
rep(r"""(ii) With
probability at least $1-\tfrac32\delta$ the over-coverage $F_{J+1}(\hat q)-(1-\alpha)$ is at most""",
r"""(ii) If $\Gamma$ reaches $M(1+2\omega_\ell)/\ell$, the most $\widehat\Delta^+$ can be, then with
probability at least $1-\tfrac32\delta$ the over-coverage $F_{J+1}(\hat q)-(1-\alpha)$ is at most""")

# stated costs: what the runs paid for the cycle, and the variance allowance
rep(r"""$g\sum_p\lvert W_p/W-1/P\rvert$, with $W_p$ the weight on place $p$ of the cycle: computed from the realised weights,
paid in the level, and negligible for weights that depend on age alone (Lemma~\ref{lem:cycle}).""",
r"""$g\sum_p\lvert W_p/W-1/P\rvert$, with $W_p$ the weight on place $p$ of the cycle. For weights that depend on age alone
this is small (Lemma~\ref{lem:cycle}), and Runs~L and~S paid no separate term for it (Table~\ref{tab:inputs}); where
weights follow a state it is computed from the realised weights and paid in the level.""")
rep(r"""$\pos{\mu-k\Delta}$ with $\mu$ the water level of Corollary~\ref{cor:window}(b) ($\bar q=1$ when $\varsigma>0$), and the""",
r"""$\pos{\mu-k\Delta}$ with $\mu$ the water level of Corollary~\ref{cor:window}(b) (when $\varsigma>0$: $\bar q=1$, and
$\alpha+\mu$ grows by $e'=\varsigma\lVert w^2\rVert_2/\lVert w\rVert_2^2$ in its dispersion term), and the""")
rep(r"""allowance $\varsigma=0.05$ & other dependence, cycle & cycle at most $0.0014$, inside the $0.004$ paid; other dependence not audited\\""",
r"""allowance $\varsigma=0.05$ & other dependence, cycle & cycle at most $0.0014$ of the $0.004$ paid in the level and $0.0022$ of the $0.005$ in the variance; other dependence not audited\\""")
open(p, "w").write(s); print("theory patched")
