import re
p = "/home/claude/revised/sec_appendix.tex"; s = open(p).read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80])
    s = s.replace(old, new)

# A. Theorem 2: the bound is joint with the state
rep(r"""states gives $\delta$, given $\cF_{J_0}$ and hence also unconditionally. The decomposition of coverage given the past is the
definition of $D^{(s)}_0$.""",
r"""states gives $\delta$, given $\cF_{J_0}$ and hence also unconditionally. The bound for a state is joint with the target
being in it. Given $\{s_{J+1}=s\}$ it is $\delta/(K\,\PP(s_{J+1}=s\mid\cF_{J_0}))$, and no better for a state read off the
scores, which depends on the same scores as $\Xi$ (Remark~\ref{rem:endo}). The decomposition of coverage given the past is
the definition of $D^{(s)}_0$.""")

# B. Theorem 3(b): two forms of the two-point step
rep(r"""$\lvert h-g_i\rvert\le c_i$, so $P_1\in\cC_c$ by Lemma~\ref{lem:family}(a). By
Lemma~\ref{lem:family}(c) the divergence between the two pasts is at most
$2\sum_ig_i^2/(\alpha(1-\alpha))\le\tfrac12$, so their total variation is at most $\tfrac12$ by
Pinsker's inequality. Validity in $P_1$ means $\hat q\ge u_h$ on an event of $P_1$-probability
$1-\delta$; that event has $P_0$-probability at least $\tfrac12-\delta$, and under $P_0$ the coverage
of $\hat q\ge u_h$ is at least $u_h\ge p+\tfrac23h$.
\end{proof}""",
r"""$\lvert h-g_i\rvert\le c_i$, so $P_1\in\cC_c$ by Lemma~\ref{lem:family}(a). By
Lemma~\ref{lem:family}(c) the divergence of the past under $P_1$ from the past under $P_0$ is
$\KL\le2\sum_ig_i^2/(\alpha(1-\alpha))=2V(\varepsilon)/(\alpha(1-\alpha))$. Let $A=\{\hat q<u_h\}$, an event of the data
(and of the rule's own draw, if it randomises, whose law is the same in both worlds). Validity in $P_1$ gives
$P_1(A)\le\delta$, since $F^h(\hat q)<p$ on $A$; and under $P_0$ the coverage off $A$ is at least
$F^0(u_h)=u_h\ge p+\tfrac23h$ (Lemma~\ref{lem:family}(b)). It remains to bound $P_0(A)$.
\emph{By Pinsker's inequality:} if $V(\varepsilon)\le\tfrac14\alpha(1-\alpha)$ then $\KL\le\tfrac12$, the total variation is
at most $\tfrac12$, and $P_0(A)\le\tfrac12+\delta$.
\emph{By the binary divergence:} with $\mathrm{kl}(a,b)=a\log\tfrac ab+(1-a)\log\tfrac{1-a}{1-b}$, the data-processing
inequality gives $\mathrm{kl}(P_0(A),P_1(A))\le\KL$. For $b\le a$, $\mathrm{kl}(a,b)$ increases in $a$ and decreases in $b$,
so if $P_0(A)>\tfrac12$ then, as $P_1(A)\le\delta<\tfrac12$,
$\KL>\mathrm{kl}(\tfrac12,\delta)=\tfrac12\log\{1/(4\delta(1-\delta))\}=\tfrac12L_\delta$. Hence $P_0(A)\le\tfrac12$ whenever
$2V(\varepsilon)/(\alpha(1-\alpha))\le\tfrac12L_\delta$. Finally $L_\delta\ge L-\log4\ge L/2$ for $\delta\le\tfrac1{16}$.
The same step applies wherever a proof below asks for a divergence of at most $\tfrac12$: $\tfrac12L_\delta$ serves, with
probability $\tfrac12$ in place of $\tfrac12-\delta$. Theorems~\ref{thm:res} and~\ref{thm:sdlb} are stated in the first form.
\end{proof}""")

# C. Corollary 3
rep(r"""\begin{proof}[Proof of Corollary~\ref{cor:rates}]
Solve $N(\varepsilon)\varepsilon^2\asymp\alpha$. (i) $N(\varepsilon)=\lfloor\varepsilon/\Delta\rfloor$.
(ii) $N(\varepsilon)=0$ for $\varepsilon<c_{\min}$; take $\varepsilon\uparrow\min(c_{\min},\alpha/2)$ in Theorem~\ref{thm:count}(b).
\end{proof}""",
r"""\begin{proof}[Proof of Corollary~\ref{cor:rates}]
Solve $N(\varepsilon)\varepsilon^2\asymp\alpha L$. (i) $N(\varepsilon)=\min\{J,\lfloor\varepsilon/\Delta\rfloor\}$ for a
history of $J$ steps: $\varepsilon^3/\Delta\asymp\alpha L$ when the history holds $\varepsilon^\ast/\Delta$ steps, and
$J\varepsilon^2\asymp\alpha L$ when it is shorter.
(ii) With $h=\min(c_{\min},\alpha/2)$ every $g_i=\pos{h-c_i}$ is zero, so the past has the same law under $P_0$ and under
the world $P_1$ of the proof of Theorem~\ref{thm:count}(b). Validity in $P_1$ gives $\hat q\ge u_h$ with probability
$1-\delta$, in both worlds, and $F^0(u_h)\ge p+\tfrac23h$.
\end{proof}""")

# D. Theorem 4
rep(r"""$P_\tau$ and $P_0$ differ only in the $b$ scores of period $J$, with divergence at most
$2b\tau^2/(\alpha(1-\alpha))\le\tfrac12$ (Lemma~\ref{lem:family}(c)).""",
r"""$P_\tau$ and $P_0$ differ only in the $b$ scores of period $J$, with divergence at most
$2b\tau^2/(\alpha(1-\alpha))\le\tfrac12$ (Lemma~\ref{lem:family}(c), which needs $\tau\le\alpha/2$: beyond it the shift
$u_\tau-p$ falls below $\tfrac23\tau$).""")

# E. Theorem 5: the grid
rep(r"""$\Delta(P)\le M\rho_\ell\le M(\Dhat_\ell+2\omega_\ell)/\ell=\widehat\Delta^+\le\Dbar$.""",
r"""$\Delta(P)\le M\rho_\ell\le M(\Dhat_\ell+2\omega_\ell)/\ell=\widehat\Delta^+\le\Dbar$ whenever the grid holds a value
at or above $\widehat\Delta^+$; otherwise the rule returns $+\infty$, which is valid.""")
rep(r"""because $\ell\rho_\ell=\norm{\bar F_2-\bar F_1}\le\ell\Delta(P)$; rounding costs a factor $\theta$. By""",
r"""because $\ell\rho_\ell=\norm{\bar F_2-\bar F_1}\le\ell\Delta(P)$. Since $\Dhat_\ell\le1$, a grid that reaches
$M(1+2\omega_\ell)/\ell$ always holds a value at or above $\widehat\Delta^+$, and rounding costs a factor $\theta$; on a
shorter grid the rule can return $+\infty$ and over-cover by $\alpha$ at a world where $\mu_0$ is small, which is why (ii)
asks for the reach. By""")
rep(r"""the grid $\Gamma=\{10^{-6}\cdot2^{k/2}:k=0,\dots,40\}$, $\delta/2$ for the rate estimate and""",
r"""the grid $\Gamma=\{10^{-6}\cdot2^{k/2}:k=0,\dots,40\}$ (it reaches $1.05$, and $M(1+2\omega_\ell)/\ell\le0.05$ here, as
Theorem~\ref{thm:sd}(ii) asks), $\delta/2$ for the rate estimate and""")
rep(r"""the anchored grid of Corollary~\ref{cor:sdplus} (ratio $\sqrt2$, 40 values)""",
r"""the anchored grid of Corollary~\ref{cor:sdplus} (ratio $\sqrt2$, 40 values, which reach $M(1+2\omega_\ell)/\ell$ for any
$\ell b\le10^{12}$)""")

# Corollary 1(b): what the optimality is of
p2 = "/home/claude/revised/sec_theory.tex"; t = open(p2).read()
old = r"""and with $\kappa$ held fixed, no
weights meet (a) with a margin below the solution $\mu^\ast$ of $V(\mu)=\kappa^2$."""
assert t.count(old) == 1
t = t.replace(old, r"""and with $\kappa$ held fixed and the range term left out, no
weights meet (a) with a margin below the solution $\mu^\ast$ of $V(\mu)=\kappa^2$."""); open(p2, "w").write(t)

# F. what the runs paid for the cycle: both weighted means
rep(r"""the day types lie within $g=0.031$ of their week at the week's $0.8$-quantile in the median series ($0.061$ at
the 90th percentile, $0.17$ at most); the lemma then gives $0.0014$ in the median and $0.0046$ at most, and the weighted
average of the measured weekly pattern under the certificate's weights is $0.0003$ in the median and $0.0014$ at most
(the same computation checks the lemma's constants by linear programming: the largest
attainable averages are 70--83\% of its bounds).""",
r"""the day types lie within $g=0.031$ of their week at the week's $0.8$-quantile in the median series ($0.061$ at
the 90th percentile, $0.17$ at most); the lemma then gives $0.0014$ in the median and $0.0046$ at most, and the weighted
average of the measured weekly pattern under the certificate's weights is $0.0003$ in the median and $0.0014$ at most
(the same computation checks the lemma's constants by linear programming: the largest
attainable averages are 70--83\% of its bounds). The corollary enlarges two allowances, so both averages matter: with
squared weights, against the variance allowance $e'\approx0.005$, the measured pattern averages $0.0004$ in the median
and $0.0022$ at most. Neither allowance is exceeded on any of the 168 series; the cycle takes up to 37\% of $e$ and 48\%
of $e'$, which were stated for another purpose, and the lemma's bounds, which are not attained, exceed them on two and
five series.""")

# G. Run L: where the constants come from; DtACI
rep(r"""need, and nothing of the run's own days. No selection is involved""",
r"""need, and nothing of the run's own days. The constants thus come from \emph{later} days of the same series than the days
they are used on: the run tests whether stated bounds transfer between disjoint stretches of a series, not a deployment
forward in time. No selection is involved""")
rep(r"""East, whose stated gap is $0.06$, certify none. The mean coverage has standard error $0.001$--$0.009$ over days.""",
r"""East, whose stated gap is $0.06$, certify none. The mean coverage has standard error $0.001$--$0.009$ over days. Of the
online rules at the nominal level, DtACI is flagged on $1.1$--$2.8$\% of the certified days at $\alpha=0.2$ and
$0.7$--$4.5$\% at $0.1$, on fewer days than ACI in 11 of the 13 rows and at the same widths.""")
rep(r"""conformal and a 28-day window (one threshold a day), ACI and the quantile tracker (updated every hour). Holds: certified""",
r"""conformal and a 28-day window (one threshold a day), ACI, DtACI and the quantile tracker (updated every hour). Holds: certified""")
rep(r"""\setlength{\tabcolsep}{3.1pt}
\begin{tabular}{@{}lcccccccccccccccc@{}}
\toprule
& & \multicolumn{6}{c}{SD-WF+, days as observations} & \multicolumn{2}{c}{split} & \multicolumn{2}{c}{28-day window} & \multicolumn{2}{c}{ACI} & \multicolumn{2}{c}{tracker} & \\
\cmidrule(lr){3-8}\cmidrule(lr){9-10}\cmidrule(lr){11-12}\cmidrule(lr){13-14}\cmidrule(lr){15-16}
Series & $\phi,d$ & cert. & level & cov. & flag & width & year & cov. & flag & flag & width & flag & width & flag & width & holds\\""",
r"""\setlength{\tabcolsep}{2.5pt}
\begin{tabular}{@{}lcccccccccccccccccc@{}}
\toprule
& & \multicolumn{6}{c}{SD-WF+, days as observations} & \multicolumn{2}{c}{split} & \multicolumn{2}{c}{28-day window} & \multicolumn{2}{c}{ACI} & \multicolumn{2}{c}{DtACI} & \multicolumn{2}{c}{tracker} & \\
\cmidrule(lr){3-8}\cmidrule(lr){9-10}\cmidrule(lr){11-12}\cmidrule(lr){13-14}\cmidrule(lr){15-16}\cmidrule(lr){17-18}
Series & $\phi,d$ & cert. & level & cov. & flag & width & year & cov. & flag & flag & width & flag & width & flag & width & flag & width & holds\\""")

# H. Run S: burn-in, quarter counts, matched quarters
rep(r"""forecasts. A column is excluded if more than 5\% of its hourly loads are zero before its first evaluation day (five
columns). Forecaster, scores and label as in the second run; the first 180 scored days are a burn-in and the 881 after
it are evaluated.""",
r"""forecasts. A column is excluded if more than 5\% of its hourly loads are zero before its first evaluation day (five
columns). Forecaster, scores and label as in the second run; the first 180 scored days are a burn-in and the 881 after
it are evaluated. The burn-in stays in the history, so its days carry weight in the first windows.""")
rep(r"""D3 with 24 of 1{,}566 quarters below $0.8$ ($1.5$\%; 147
series have none, eight one and eight two). The prediction is met: on the 168 series the long window is below $0.8$ in
200 of 1{,}680 quarters ($11.9$\%).""",
r"""D3 with 24 of 1{,}566 quarters below $0.8$ ($1.5$\%; of the 163 series
that have a quarter of 45 certified days, 147 have none below, eight one and eight two). The prediction is met: on the
168 series the long window is below $0.8$ in 200 of its own 1{,}680 quarters ($11.9$\%), the comparison the protocol
fixed; on the primary arm's 1{,}566 quarters and days, all of which the long window also certifies, in 195 ($12.5$\%).""")
rep(r"""\paragraph{How many independent quarters? (computed for this revision).}""",
r"""\paragraph{The burn-in in the window (computed for this revision).} Run~S states $\phi$ and $d$ from a series' burn-in
and then lets those days carry weight: on 22\% of the certified days, up to the 249th evaluation day, the window reaches
into the days the two bounds were computed from. Theorem~\ref{thm:main} takes its bounds as fixed before the scores they
govern, so those days are outside its letter, and the rules of the state account below give the burn-in no weight for
this reason. The run's results do not rest on them. On the 106{,}982 certified days whose window lies after the burn-in,
every one of the 168 series has a mean coverage of at least $0.865$ and 19 of 1{,}243 quarters ($1.5$\%) are below
$0.8$; on the others, one of 163 series is below $0.8$ and 6 of 318 quarters ($1.9$\%).

\paragraph{How many independent quarters? (computed for this revision).}""")

# I. the quarter shares are descriptive
rep(r"""And within one calendar quarter the
share of series below $0.8$ estimates, for that quarter, the probability that the claim bounds by $\delta=10$\%: it is
at most $3.8$\% in each of the ten quarters for the primary arm, and above 10\% in five of them, up to $29.8$\%, for
the other (Figure~\ref{fig:calc}d).""",
r"""And within one calendar quarter the
share of series below $0.8$ is at most $3.8$\% in each of the ten quarters for the primary arm, and above 10\% in five
of them, up to $29.8$\%, for the other (Figure~\ref{fig:calc}d). These shares describe the runs. They do not estimate
the probability that $\delta$ bounds, which is over the pasts of one target's threshold: a quarter's mean coverage is
another event, and Figure~\ref{fig:calc}c, where pasts are resampled and the target's law is known, is where $\delta$
is read.""")

# J. what the measured effect is
rep(r"""its mean coverage over all certified days less its mean coverage over certified bad days: a paired contrast within the
series, in which the certificate's slack, common to both means, cancels.""",
r"""its mean coverage over all certified days less its mean coverage over certified bad days: a paired contrast within the
series, in which the certificate's slack, common to both means, cancels. It is taken at the rule's own thresholds, which
move from day to day and contain the previous day's scores: it is the effect on the deployed threshold, and equals the
difference $\Fs-F^{(s)}$ at a fixed quantile (Definition~\ref{def:suff}) only as far as the threshold does not move with
the state.""")

# K. Table 11
rep(r"""certificate given the state fails given its state in at most $1.0$\% of pasts (bound 5\%); at four times the stated drift it
fails in 20\% of good-state pasts, the point""",
r"""certificate given the state fails in at most $1.0$\% of a state's pasts and $0.7$\% of all pasts. Theorem~\ref{thm:state}
bounds the second share, by $\delta/K=5$\% for each state; for the first, the bound is 5\% over the state's share of
targets, about 7\% and 20\% here (Remark~\ref{rem:inhand}). At four times the stated drift it
fails in 20\% of good-state pasts (15\% of all), the point""")
rep(r"""so it is informative but not sufficient (about a fifth of periods are bad; a recent window covers about $0.07$ less after
one).""",
r"""so it is informative but not sufficient (a quarter of targets are bad; a recent window covers about $0.07$ less after
one).""")
rep(r"""effect grows after the offset was stated. Fail: certified and coverage given the state below the promise, as a share of all
pasts with a target in that state; the certificate given the state may fail on at most 5\% per state.}""",
r"""effect grows after the offset was stated. Targets: the share of pasts whose target is in the state. Fail: certified and
coverage given the state below the promise, as a share of the pasts with a target in that state; joint: the same as a share
of all pasts, which is what Theorem~\ref{thm:state} bounds, by 5\% for each state.}""")
rep(r"""\begin{tabular}{@{}llccccccc@{}}
\toprule
& & \multicolumn{4}{c}{Certify (given the state)} & Ignore & \multicolumn{2}{c}{State the offset}\\
\cmidrule(lr){3-6}\cmidrule(lr){7-7}\cmidrule(l){8-9}
world & state & certified & promise & fail & fail given past & fail & lower & raise\\""",
r"""\begin{tabular}{@{}llccccccccc@{}}
\toprule
& & & \multicolumn{5}{c}{Certify (given the state)} & Ignore & \multicolumn{2}{c}{State the offset}\\
\cmidrule(lr){4-8}\cmidrule(lr){9-9}\cmidrule(l){10-11}
world & state & targets & certified & promise & fail & joint & fail given past & fail & lower & raise\\""")

# L. the noise constant: what sharper valid forms buy
rep(r"""The first is common to exponential
inequalities; the other two are what a bound on a variance, with nothing assumed about tails, leaves open. By""",
r"""The first is common to exponential
inequalities; the other two are what a bound on a variance, with nothing assumed about tails, leaves open. Two sharper
forms stay valid: Freedman's inequality as he states it, of which the second radius of \eqref{eq:radius} is a relaxation,
and the variance proxy $(\alpha+\mu)(1-\alpha-\mu)$, since $q(1-q)$ increases up to $q=\tfrac12$. Together they lower the
margin by 9\%, from $0.047$ to $0.043$ (11\% with $\bar q=1$, from $0.055$ to $0.049$): a quarter of the way to what
pasts built from real weeks need. Our runs keep the constant they were fixed with, and no inequality buys much more: by""")

# N. why the learned-similarity rules are not evaluated
rep(r"""\citep{xu2021enbpi}). None claims a calibration-conditional guarantee, so they are not competitors for the claim studied
here; and our re-implementations for a one-sided threshold, run under this paper's protocol and not at their authors'
settings, did not reproduce the published behaviour of all of them, so their coverage would describe our code and not
the methods.""",
r"""\citep{xu2021enbpi}). Like ACI and NexCP, which we do evaluate, none claims a calibration-conditional guarantee. The
difference is that those two are a few lines that we run as published, while our re-implementations of the learned
methods for a one-sided threshold, run under this paper's protocol and not at their authors' settings, did not
reproduce the published behaviour of all of them: their coverage would describe our code and not the methods.""")

# O. one name for each run
rep(r"""measurement of the state's effect with its two further runs, and what was computed after the runs. The body's
\emph{Run~L} (drift learned) is the supplement's \emph{third run} (Appendix~\ref{app:confirm3}) and its \emph{Run~S}
(drift stated) the \emph{fourth run} (Appendix~\ref{app:confirm4}); the supplement's files use the same numbers.""",
r"""measurement of the state's effect with its two further runs, and what was computed after the runs. \emph{Run~L} (drift
learned, Appendix~\ref{app:confirm3}) and \emph{Run~S} (drift stated, Appendix~\ref{app:confirm4}) followed two pilot
runs; they are the 3rd and 4th runs in the supplement's files, and the two runs on the state's effect are the fifth and
sixth.""")
for old, new in (("the third and fourth runs", "Runs~L and~S"), ("The third run's", "Run~L's"), ("the third run's", "Run~L's"), ("The third run", "Run~L"), ("the third run", "Run~L"),
                 ("Third run:", "Run~L:"), ("The fourth run's", "Run~S's"), ("the fourth run's", "Run~S's"), ("The fourth run", "Run~S"), ("the fourth run", "Run~S"), ("\\textbf{Fourth run}", "\\textbf{Run~S}")):
    k = s.count(old); s = s.replace(old, new); print(f"{old!r}: {k}")
open(p, "w").write(s); print("appendix patched")
