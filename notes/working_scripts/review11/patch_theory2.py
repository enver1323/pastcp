p = "/home/claude/revised/sec_theory.tex"; s = open(p).read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:70])
    s = s.replace(old, new)
rep(r"""The bound is joint with the state: given a state read off the scores it is
$\delta/(K\pi)$ (Remark~\ref{rem:inhand}).""",
r"""The bound is joint with the state: given a state of probability $\pi$ that is read off the
scores, it is $\delta/(K\pi)$ (Remark~\ref{rem:inhand}).""")
rep(r"""(b) \emph{Needed.} Let $L_\delta=\log\{1/(4\delta(1-\delta))\}$, at least $L/2$ for $\delta\le\tfrac1{16}$. If""",
r"""(b) \emph{Needed.} Let $\delta<\tfrac12$ and $L_\delta=\log\{1/(4\delta(1-\delta))\}$, at least $L/2$ for
$\delta\le\tfrac1{16}$. If""")
rep(r"""and Runs~L and~S paid no separate term for it (Table~\ref{tab:inputs});""",
r"""and Runs~L and~S paid no separate term for it (Table~\ref{tab:inputs}, Appendix~\ref{app:dep});""")
open(p, "w").write(s)

p = "/home/claude/revised/sec_intro.tex"; s = open(p).read()
rep(r"""(Sections~\ref{sec:need}--\ref{sec:learn}): a margin $\varepsilon$ needs about $\alpha/\varepsilon^2$ periods within
cost $\varepsilon$, so $\varepsilon^\ast\asymp(\alpha\Delta)^{1/3}$ under drift $\Delta$ per period, even where nothing
drifts; data alone never certifies pooling, and learning the drift rate costs a factor that cannot be removed.""",
r"""(Sections~\ref{sec:need}--\ref{sec:learn}): a margin $\varepsilon$ needs about $\alpha\log(1/\delta)/\varepsilon^2$
periods within cost $\varepsilon$, with matching upper and lower bounds, so
$\varepsilon^\ast\asymp(\alpha\Delta\log(1/\delta))^{1/3}$ under drift $\Delta$ per period, even where nothing drifts;
data alone never certifies pooling, and learning the drift rate costs a factor that cannot be removed.""")
rep(r"""the ones that certify a level at the smallest margin, and a state enters""", r"""the ones that certify a level at the smallest margin our bound allows, and a state enters""")
open(p, "w").write(s)

p = "/home/claude/revised/sec_rest.tex"; s = open(p).read()
# Figure 4 caption: the line at delta belongs to panel (c) only
rep(r"""pasts. (c) Share of such pasts below $0.8$ at multiples of the stated drift. (d) Run~S: share of series below $0.8$ by
quarter, at the stated drift and at a tenth of it. Dashed: $\delta$.}""",
r"""pasts. (c) Share of such pasts below $0.8$ at multiples of the stated drift (dashed: $\delta$). (d) Run~S: share of
series below $0.8$ by quarter, at the stated drift and at a tenth of it.}""")
# Table 2 caption: denominators, and the dashes
rep(r"""quarters below $0.8$ (\%; Run~L: 216 quarters of nine regional series; Run~S: 1{,}566 of 168 client series).
$\uparrow$: at the certified level. Pre-specified: Run~S's first two rows; NexCP and ACI (one threshold a day) were
computed after the runs.}""",
r"""quarters below $0.8$ (\%; Run~L: 216 quarters of nine regional series; Run~S: 1{,}566 of 168 client series, and for
the drift$/10$ row its own 1{,}680). $\uparrow$: at the certified level. Pre-specified: Run~S's first two rows; NexCP
and ACI (one threshold a day) were computed after the runs, on Run~S only (--; Run~L's hourly ACI and DtACI:
Table~\ref{tab:confirm3}).}""")
# runs: what 'flagged' means, where Run L's constants come from, the burn-in, the matched quarters
rep(r"""inputs, three checks on mean coverage and on flagged days, and for
Run~S one prediction were written down before any of its days was scored (Appendix~\ref{app:limits}). \emph{Run~L,
the drift learned.} On twelve regional series SD-WF+ certifies level $0.8$ on 59--80\% of the days of the six longer
than ten years, 3--29\% of three shorter ones and none of the other three; all checks pass, and no quarter is below its
level.""",
r"""inputs, three checks on mean coverage and on flagged days (days with significantly too few scores covered), and for
Run~S one prediction were written down before any of its days was scored (Appendix~\ref{app:limits}). \emph{Run~L,
the drift learned.} On twelve regional series SD-WF+ certifies level $0.8$ on 59--80\% of the days of the six longer
than ten years, 3--29\% of three shorter ones and none of the other three; all checks pass, and no quarter is below its
level. Its $\phi$ and $d$ were stated from later days of the same series: a test of transfer, not of deployment.""")
rep(r"""$1.5$\% of the quarters are below $0.8$. The prediction held: the certificate that states a tenth of the drift is below
$0.8$ in $11.9$\% of the same quarters.""",
r"""$1.5$\% of the quarters are below $0.8$ (the same on the 78\% of certified days whose window lies after the burn-in).
The prediction held: the certificate that states a tenth of the drift is below $0.8$ in $11.9$\% of its quarters, and
in $12.5$\% of the same ones.""")
rep(r"""pooled threshold a bad day lowers coverage by $0.04$ to $0.055$: the state's effect. It is the price of pooling across""",
r"""pooled threshold a bad day lowers coverage by $0.04$ to $0.055$: the state's effect, as the deployed thresholds show it. It is the price of pooling across""")
# reversal: what the guard does and does not catch
rep(r"""They fail when the drift
reverses, as under the oscillation, where no rule that can be run holds and the guard of
Proposition~\ref{prop:guard} abstains (Table~\ref{tab:reversal}).""",
r"""They fail when the drift
reverses, as under the oscillation, where no rule that can be run holds. The guard of Proposition~\ref{prop:guard}
abstains there, but with days as periods it misses reversals faster than its blocks: at a peak, 48\% of pasts fail
with no diagnostic firing (Table~\ref{tab:reversal}).""")
rep(r"""evidence is on electricity and traffic.""", r"""evidence is on electricity and traffic, with one forecaster.""")
open(p, "w").write(s); print("ok")
