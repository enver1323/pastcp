"""Rebuild sec_appendix.tex in the order of the new body, and write sec_notes.tex with what leaves the paper.
Reads the round-6 appendix (pristine copy); line numbers refer to that file."""
import re, sys
SRC = "/home/claude/revised_round6_backup/sec_appendix.tex"
OUT = "/home/claude/revised/sec_appendix.tex"
NOTES = "/home/claude/revised/sec_notes.tex"
lines = open(SRC).read().split("\n")
def L(a, b):
    return "\n".join(lines[a - 1:b]) + "\n"
def must(text, a, b):
    assert a in text, a[:70]
    return text.replace(a, b)

# anchors: check that the line numbers still say what the plan assumes
chk = {31: r"\section{Proofs for Sections", 183: r"\subsection{The two-sided certificate", 482: r"\section{Proofs for Section~\ref{sec:learn}}",
       490: r"\subsection{A second axiom", 581: r"\subsection{Steady drift", 766: r"\subsection{When the axiom fails",
       823: r"\paragraph{A class with random walks.}", 852: r"\subsection{Where certification starts}", 861: r"\begin{proposition}[A start floor",
       886: "So no honest rule certifies", 911: r"\section{Dependent scores", 1274: r"\section{Experimental details}",
       1380: r"\paragraph{Worst-case family.}", 1386: r"\paragraph{Relative magnitudes", 1420: r"\paragraph{A rare regime",
       1449: r"\subsection{Learned-similarity methods}", 1461: r"\section{The real series}", 1474: r"\subsection{Scores as observations}",
       1483: "A day is flagged if", 1524: r"\subsection{The data rejects", 1526: r"\paragraph{The guard and its horizon.}",
       1532: r"\paragraph{Real series.}", 1539: r"\paragraph{What shared shocks do", 1570: r"\subsection{The pipeline with days",
       1572: r"\paragraph{Definition.}", 1581: r"\paragraph{Development.}", 1587: r"\paragraph{The plug-ins are assumptions.}",
       1593: r"\paragraph{The first two runs.}", 1614: r"\subsection{The third run", 1659: r"\paragraph{Other rules on the certified days.}",
       1673: r"\paragraph{The assumptions.}", 1680: r"\paragraph{A certificate in hand", 1689: r"\paragraph{An audit of the learned costs",
       1725: r"\paragraph{The series' own drift", 1804: r"\subsection{The stated-drift certificate and the fourth run}",
       1966: r"\paragraph{Coverage given the past", 1988: r"\paragraph{The state's effect: ignored", 2168: r"\begin{table}[h]",
       2186: r"\paragraph{Read after the run.}", 2201: r"\subsection{After the runs", 2337: r"\subsection{The fifth run",
       2399: r"\subsection{The sixth run", 2453: r"\begin{table}[h]", 2473: r"\subsection{What the checks can and cannot see}",
       2492: r"\paragraph{Drift that reverses", 2523: r"\paragraph{Compute.}", 2530: r"\section{The closest prior work"}
for n, s in chk.items():
    assert lines[n - 1].startswith(s), (n, lines[n - 1][:60])
assert lines[884 - 1].strip() == r"\end{proof}" and lines[2184 - 1].strip() == r"\end{table}" and lines[2471 - 1].strip() == r"\end{table}"
assert lines[1489 - 1].rstrip().endswith("about 15\\%.") and lines[1537 - 1].strip() != "" and lines[1538 - 1].strip() == ""

MAP = r"""\paragraph{A map of the appendix.} The appendix follows the body. Throughout, $p=1-\alpha$. Secondary analyses that
earlier versions carried here are in the supplementary notes (\texttt{supplementary\_notes.pdf} in the supplement, with the
code and outputs): a second axiom (relative magnitudes), a class with random walks, the development on four other series
and two pilot runs, and further audits of Run~L.

\begin{center}\footnotesize
\begin{tabular}{@{}p{0.2\textwidth}p{0.56\textwidth}p{0.17\textwidth}@{}}
\toprule
Where & What it holds & Supports\\
\midrule
Appendix~\ref{app:cert} & Proofs of Theorem~\ref{thm:main}, Theorem~\ref{thm:state} and Corollary~\ref{cor:suff}; the
two-sided certificate with regimes (Theorem~\ref{thm:cert}); the converse and the count (Theorems~\ref{thm:conv},
\ref{thm:count}) & Sections~\ref{sec:cert}, \ref{sec:need}\\\addlinespace[2pt]
Appendix~\ref{app:sd} & Learned costs: resolution, steady drift and its lower bounds, what the certificate keeps when
the axiom fails, where certification starts & Section~\ref{sec:learn}\\\addlinespace[2pt]
Appendix~\ref{app:dep} & Stated costs, for days as observations: dispersion, a label, dependence paid on average, the
weekly cycle & Section~\ref{sec:learn}\\\addlinespace[2pt]
Appendix~\ref{app:real}--\ref{app:confirm4} & The real series and the forecaster; Run~L (the supplement's third run) and
Run~S (its fourth) with their audits; the state's effect: the account (Table~\ref{tab:state}), the price of stating
(Table~\ref{tab:factor}), the simulation (Table~\ref{tab:sim}), the ladder of shortfalls (Table~\ref{tab:suff}) &
Section~\ref{sec:real}\\\addlinespace[2pt]
Appendix~\ref{app:run5}, \ref{app:run6} & The fifth run (traffic) and the sixth (New England zones), with their protocols,
checks and one deviation & Section~\ref{sec:real}\\\addlinespace[2pt]
Appendix~\ref{app:after}, \ref{app:checks} & After the runs: the week, the window, resampled pasts; what the checks can
and cannot see & Section~\ref{sec:real}\\\addlinespace[2pt]
Appendix~\ref{app:exp} & Other experiments: rules, the synthetic study, shared shocks, drift that reverses, and how the
learned-similarity rules of Figure~\ref{fig:past} were run & Sections~\ref{sec:other}, \ref{sec:related}\\\addlinespace[2pt]
Appendix~\ref{app:prior} & The closest prior work, side by side & Section~\ref{sec:related}\\
\bottomrule
\end{tabular}
\end{center}

"""

WF = r"""\begin{figure}[h]
\centering
\includegraphics[width=0.5\textwidth]{fig_waterfill.pdf}
\caption{\textbf{Water-filling} (Corollary~\ref{cor:window}(b)) for scores that drift by $10^{-5}$ per score at the
threshold ($b=1$, $\alpha=\delta=0.1$). (a) Scores whose cost is below the water level get weight $\mu^\ast-c_k$, older
ones none. (b) $\mu^\ast$ is the smallest level at which the squared weights sum to $\kappa^2(\mu)$: here $0.026$, with
the last 2{,}591 scores weighted.}
\label{fig:wf}
\end{figure}

"""

# ---------------------------------------------------------------- A
A = L(31, 182) + WF + L(183, 481)

# ---------------------------------------------------------------- B
B = L(482, 489) + L(581, 765) + L(766, 822) + L(852, 860) + L(886, 910)
B = must(B, r"\subsection{When the axiom fails, and a class with random walks}\label{app:diffusion}",
         r"\subsection{When the axiom fails}\label{app:diffusion}")
B = must(B, r"The floor is lower, and grows with $M$ by the device of Theorem~\ref{thm:sdlb}(b):",
         r"""The floor is lower, and grows with $M$. By the device of Theorem~\ref{thm:sdlb}(b), for $M\ge2$,
$J\ge(M-1)^{2/3}$, $2\ell\le J$ and $n=Jb$, at the stationary world every rule honest over $\SD(M,\ell)$ over-covers by
$\tfrac23\min\{\alpha/2,\,c_M\sqrt{\alpha(1-\alpha)/(n+b)}\}$ with probability at least $\tfrac12-\delta$, where
$c_M=\tfrac{\sqrt3}{4}\bigl(1+\tfrac14(M-1)^{1/3}\bigr)$ (the proof is in the supplementary notes).""")
B = must(B, r"(Appendix~\ref{app:guardtest} says how $c$ was chosen)", r"(Appendix~\ref{app:exp} says how $c$ was chosen)")

# ---------------------------------------------------------------- C
C = L(911, 1273)

# ---------------------------------------------------------------- D: the real series
D_INTRO = r"""\section{The real series}\label{app:limits}

This appendix gives the data and the forecaster, the two runs fixed in advance that Section~\ref{sec:real} reports, the
measurement of the state's effect with its two further runs, and what was computed after the runs. The body's
\emph{Run~L} (drift learned) is the supplement's \emph{third run} (Appendix~\ref{app:confirm3}) and its \emph{Run~S}
(drift stated) the \emph{fourth run} (Appendix~\ref{app:confirm4}); the supplement's files use the same numbers. All
protocols are our own dated records, written before the days they concern were scored and in the later cases minutes
before launch; none is a public registration, and we call the runs pre-specified, not registered.

\subsection{Data, forecaster, and the unit of observation}\label{app:real}

\paragraph{Data, forecaster and flags.} The runs use hourly series with days as periods: twelve regional load series of
the PJM system, the client series of the UCI electricity file and the road-traffic sensors of \citet{lai2018}, and eight
load zones of New England \citep{hong2019}; each run's subsection says which series it used and which had been read
before. Scores are the absolute residuals of a ridge regression ($\lambda=1$, standardised features) refitted each day on
the last 28 days. The forecaster and every part of the pipeline were developed on four other public series, which the
supplementary notes list with their results; nothing in the body is computed on them.

"""
D1_MID = r"""
\paragraph{Why days are the observations.}\label{app:guardtest} A steady-drift certificate needs a unit of observation:
the scores up to a gap $\eta$ (Corollary~\ref{cor:sddep}), or the periods with a bounded dispersion
(Proposition~\ref{prop:disp}). The development series (ELEC2, ETTm1, French spot prices and one more) reject the first.
"""
D1_END = r"""
\paragraph{Two pilot runs.} Before the runs reported here the pipeline met new data twice, each time once and under a
protocol written in advance (the supplement's first and second runs; supplementary notes): first on four series of
other kinds, then on the last 1{,}096 days of the twelve PJM series and on four client columns drawn at random among
those never used. Their checks passed, but the
previous day predicted more of a day's miss share than the certificates tolerate. This led first to the label allowance
and then to the third run, with inputs fixed in advance.

"""
real_para = L(1532, 1537)
real_para = must(real_para, r"\paragraph{Real series.} With days as periods,", "With days as periods,")
pipe_def = L(1572, 1580)
pipe_def = must(pipe_def, r"\paragraph{Definition.} Days are the observations", r"\paragraph{The pipeline of Run~L.}\label{app:pipeline} Days are the observations")
D = (D_INTRO + L(1483, 1489) + D1_MID + real_para + "\n" + pipe_def + "\n" + L(1587, 1592) + D1_END
     + L(1614, 1658) + L(1673, 1679) + L(1689, 1724)
     + L(1804, 1965) + L(1988, 2167) + L(2186, 2200)
     + L(2337, 2452) + "\n"
     + L(2201, 2336) + L(2473, 2491))
D = must(D, r"\paragraph{Results (Tables~\ref{tab:state}, \ref{tab:run6checks} and~\ref{tab:run6zones}).}",
         r"\paragraph{Results (Tables~\ref{tab:state} and~\ref{tab:run6checks}; zone by zone in the supplementary notes).}")
D = must(D, "(item~3 of\nSection~\\ref{sec:exp})", "(Section~\\ref{sec:real})")
D = must(D, "Section~\\ref{sec:exp} (item 3), at", "Section~\\ref{sec:real}, at")

# ---------------------------------------------------------------- E: other experiments
LEARNED = r"""\subsection{Learned-similarity rules, and the pasts they select (Figure~\ref{fig:past})}\label{app:learned}

Figure~\ref{fig:past} shows, for one prediction, the weight each rule puts on each past day. The series and the day
were picked by a rule, not by eye: among the client series of Run~S in file order, the first with a bad day, at least
740 days into its scores, on which both the pooled certificate and the certificate given the state were issued, and of
that series the last such day (client column 3, day 1{,}059; \texttt{past\_selected.py}). Every rule is given the 540
days before it, the longest window of the two certificates rounded up to 30 days, and the weights on a day's 24 scores
are summed. \emph{Split conformal} weights every past score equally and \emph{NexCP} by $0.99^{\rm age}$ over the last
20 days, as in our runs. \emph{HopCPT} \citep{auer2023hopcpt} is our re-implementation: a linear encoder of each hour's
context, the forecaster's five features and its forecast (the context of the released configuration), a Hopfield
retrieval over the memory of the 540 days' scores, trained on the series' earlier hours by the squared error between the
retrieved and the realised score; the weights are the target's retrieval weights. \emph{DistMatch}
\citep{menadjiev2026} is our re-implementation of the released code: windows of 100 scores, matched by the
Kolmogorov--Smirnov statistic at the released configuration's threshold $0.1$, ten trees on bags of 90\%, and a quantile
forest in the leaf the query reaches; a past score's weight is its weight in that forest, averaged over the trees. The
query reaches leaves of 1{,}798 to 2{,}312 windows, and 227 of the 540 days carry weight. \emph{Ours} are the weights of
Corollary~\ref{cor:window}(b) (water level $0.056$, 186 days, level $0.861$ for a promise of $0.8$) and of
Theorem~\ref{thm:state} (102 of the 104 days in the target's state, level $0.784$ for a promise of $0.6$), as the
rule file of Run~S computes them. The effective number of days is $1/\sum_kw_k^2$ for daily weight shares $w_k$; 66\% of
split conformal's weight, 61\% of HopCPT's and 75\% of DistMatch's lies on days older than the certificate's 186.

The figure shows what each rule draws on; it does not compare coverage. An earlier version of Table~\ref{tab:syn}
included five learned-similarity methods (KOWCPI \citep{lee2025kowcpi}, SPCI \citep{xu2023spci}, HopCPT, DistMatch and
EnbPI \citep{xu2021enbpi}) as our own re-implementations for a one-sided threshold. We have withdrawn those rows. None
of the five claims a calibration-conditional guarantee, so they are not competitors for the claim studied here; and our
re-implementations, run under this paper's protocol and not at their authors' settings, did not reproduce the published
behaviour of all of them, so their coverage would describe our code and not the methods. The code and its outputs
remain in the supplement (\texttt{learned\_synthetic.py}, \texttt{learned\_real.py}).

"""
guard_h = L(1526, 1531)
shocks = L(1539, 1569)
E = (L(1274, 1385) + guard_h + shocks + L(2492, 2522) + LEARNED + L(2523, 2529))
E = must(E, r"\section{Experimental details}\label{app:exp}", r"\section{Other experiments}\label{app:exp}")

F = L(2530, len(lines))

out = MAP + A + B + C + D + E + F
open(OUT, "w").write(out)

# ---------------------------------------------------------------- the notes
def sec(title, label):
    return "\n\\section{%s}\\label{%s}\n\n" % (title, label)
N = r"""These notes hold analyses that earlier versions of the paper carried in its appendix and that no claim of the paper
rests on. They are kept so that nothing computed is lost. Theorems, tables and sections numbered without the prefix N are
the paper's; the code and outputs named here are in the supplement.
"""
N += sec("A second axiom: relative magnitudes", "n:rm") + L(490, 580) + L(1386, 1419)
N += sec("A class with random walks", "n:walks") + L(823, 851)
N += sec("Where certification starts: the lower bound", "n:start") + L(861, 885)
N += sec("A rare regime that drifts", "n:regime") + L(1420, 1448)
N += sec("Development: four series with scores as observations, and two pilot runs", "n:dev") + L(1474, 1523) + L(1581, 1586) + L(1593, 1613)
N += sec("Run~L: further audits", "n:runl") + L(1659, 1672) + L(1680, 1688) + L(1725, 1803)
N += sec("Run~S: coverage given the past, before the account of the state's effect", "n:runs") + L(1966, 1987) + L(2168, 2185)
N += sec("The sixth run, zone by zone", "n:zones") + L(2453, 2472)
N = must(N, r"\subsection{A second axiom: relative magnitudes}\label{sec:rm}", r"\label{sec:rm}")
N = must(N, r"\subsection{Scores as observations}\label{app:real}", r"\subsection{Scores as observations}")
open(NOTES, "w").write(N)

# ---------------------------------------------------------------- report: labels defined twice, and refs with no definition in the paper
lab = lambda t: re.findall(r"\\label\{([^}]*)\}", t)
body = "".join(open(f"/home/claude/revised/{f}").read() for f in ("sec_intro.tex", "sec_theory.tex", "sec_rest.tex"))
main_labels = lab(out) + lab(body)
dup = sorted({x for x in main_labels if main_labels.count(x) > 1}); print("duplicate labels in the paper:", dup)
both = sorted(set(main_labels) & set(lab(N))); print("labels in both paper and notes:", both)
refs = set(re.findall(r"\\(?:eq)?ref\{([^}]*)\}", out + body))
print("references without a label in the paper:", sorted(refs - set(main_labels)))
print("lines: appendix", out.count("\n"), "notes", N.count("\n"))
