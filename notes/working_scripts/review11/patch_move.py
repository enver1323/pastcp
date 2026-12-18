import re
A = "/home/claude/revised/sec_appendix.tex"; N = "/home/claude/revised/sec_notes.tex"
a = open(A).read(); n = open(N).read()
def cut(s, start, end):
    i = s.index(start); j = s.index(end, i)
    assert s.count(start) == 1
    return s[:i], s[i:j], s[j:]

# 1. the start floor: statement stays as a sentence, proposition and proof go to the notes
pre, prop, post = cut(a, r"\begin{proposition}[A start floor that grows with $M$]\label{prop:startlb}", r"So no honest rule certifies within $\alpha/3$ of the target before")
old_lead = r"""$n\gtrsim M^{2/3}\alpha^{-2}$. The floor is lower, and grows with $M$ by the device of Theorem~\ref{thm:sdlb}(b):

"""
assert pre.endswith(old_lead), pre[-200:]
pre = pre[:-len(old_lead)] + r"""$n\gtrsim M^{2/3}\alpha^{-2}$. The floor is lower, and grows with $M$ by the device of Theorem~\ref{thm:sdlb}(b): for
$M\ge2$ and $J\ge(M-1)^{2/3}$, at the stationary world every rule honest over $\SD(M,\ell)$ over-covers by
$\tfrac23\min\{\alpha/2,\,c_M\sqrt{\alpha(1-\alpha)/(n+b)}\}$ with probability at least $\tfrac12-\delta$, where $n=Jb$ and
$c_M=\tfrac{\sqrt3}{4}\bigl(1+\tfrac14(M-1)^{1/3}\bigr)$ (stated and proved in the supplementary notes).
"""
a = pre + post
prop = prop.rstrip() + "\n"

# 2. why days are the observations: the facts stay, the guard's verdicts go to the notes
old = r"""(Proposition~\ref{prop:disp}). The development series reject the first.
With days as periods, the guard at $c=1$, which tests exactly the days that carry weight, keeps
24\% and 23\% of ELEC2's and ETTm1's days at $\alpha=0.1$ and none of the French days; at $c=4$ it keeps at most 8\% of any
series' days. The rejection is not the trace of one old break (restricted to the last 56 days the whole-past guard still
fires on 31--98\% of days): 17--49\% of adjacent pairs of days are further apart than the 95\% point for two samples of one
law. Daily miss counts are 2.8, 14, 8.9 and 2.4 times as dispersed as independent scores
would make them, and split conformal's daily miss shares are correlated from one day to the next ($+0.09$ to $+0.32$)."""
assert a.count(old) == 1
a = a.replace(old, r"""(Proposition~\ref{prop:disp}). The development series reject the first: 17--49\% of adjacent pairs of days are further
apart than the 95\% point for two samples of one law, daily miss counts are 2.8, 14, 8.9 and 2.4 times as dispersed as
independent scores would make them, and split conformal's daily miss shares are correlated from one day to the next
($+0.09$ to $+0.32$). The guard's verdicts are in the supplementary notes.""")
guard_note = r"""\paragraph{The guard on the development series.} With days as periods, the guard at $c=1$, which tests exactly the days
that carry weight, keeps 24\% and 23\% of ELEC2's and ETTm1's days at $\alpha=0.1$ and none of the French days; at $c=4$
it keeps at most 8\% of any series' days. The rejection of scores as observations (Appendix~\ref{app:guardtest}) is not
the trace of one old break: restricted to the last 56 days the whole-past guard still fires on 31--98\% of days.

"""

# 3. the series on which the certificate abstains -> notes
pre, abst, post = cut(a, r"\paragraph{The series on which the certificate abstains.}", r"\subsection{What the checks can and cannot see}\label{app:checks}")
a = pre + post

# 4. costs at the threshold: the notes have it in full
pre, thr, post = cut(a, r"\paragraph{Costs at the threshold.} Theorem~\ref{thm:main} asks for the displacement", r"\begin{figure}[h]" + "\n" + r"\centering" + "\n" + r"\includegraphics[width=0.5\textwidth]{fig_rates.pdf}")
a = pre + post

# 5. a shorter map
old = a[:a.index(r"\section{Proofs for Sections~\ref{sec:cert}--\ref{sec:need}}")]
new = r"""\paragraph{A map of the appendix.} The appendix follows the body. Appendix~\ref{app:cert} proves the results of
Sections~\ref{sec:cert} and~\ref{sec:need}; Appendices~\ref{app:sd} and~\ref{app:dep} serve Section~\ref{sec:learn}
(learned costs, and stated costs for days as observations); Appendix~\ref{app:limits} holds the real series;
Appendix~\ref{app:exp} the other experiments and the rules of Figure~\ref{fig:past}; Appendix~\ref{app:prior} the closest
prior work. Throughout, $p=1-\alpha$. Secondary analyses are in the supplementary notes (in the supplement, with the
code and outputs).

"""
a = new + a[len(old):]

# 6. 'exactly', narrowed where the lower bound is only at the repeated worlds
for o, w in ((r"share shocks carry less information, and the next result says that the loss is exactly the factor $\phi$ that",
              r"share shocks carry less information, and the next result says that, where a period's scores repeat, the loss is the factor $\phi$ that"),
             (r"\begin{proposition}[Dispersion is priced exactly]\label{prop:displb}", r"\begin{proposition}[Dispersion in the lower bounds]\label{prop:displb}"),
             (r"drift is small enough that the range term $\tfrac13\mu b$ in $\kappa^2_\phi$ is below $\phi$, dispersion costs exactly" + "\n" + r"its factor in sample size, from above and from below.",
              r"drift is small enough that the range term $\tfrac13\mu b$ in $\kappa^2_\phi$ is below $\phi$, dispersion then costs" + "\n" + r"its factor in sample size from above and, at the repeated worlds, from below."),
             (r"periods of dependent scores with dispersion priced exactly (Proposition~\ref{prop:displb})", r"periods of dependent scores with dispersion priced in the lower bounds too (Proposition~\ref{prop:displb})")):
    assert a.count(o) == 1, o[:60]; a = a.replace(o, w)
open(A, "w").write(a)

# notes: receive the three pieces
anchor = r"\paragraph{The first two runs.}\label{app:confirm2}"
assert n.count(anchor) == 1; n = n.replace(anchor, guard_note + anchor)
anchor = r"\paragraph{What shared shocks do (Table~\ref{tab:dispsim}).}"
assert n.count(anchor) == 1
abst = abst.rstrip() + "\n\n"
floor = (r"""\paragraph{A floor on where certification starts.} Appendix~\ref{app:start} quotes the following floor, which uses
the device of Theorem~\ref{thm:sdlb}(b).

""" + prop + "\n")
n = n.replace(anchor, abst + floor + anchor)
open(N, "w").write(n)
print(len(prop.splitlines()), "lines of proposition and proof moved;", len(abst.splitlines()), "abstention;", len(thr.splitlines()), "threshold paragraph dropped")
