def patch(p, pairs):
    s = open(p).read()
    for old, new in pairs:
        assert s.count(old) == 1, (p, s.count(old), old[:70])
        s = s.replace(old, new)
    open(p, "w").write(s)
R = "/home/claude/revised/"
patch(R + "sec_theory.tex", [
 (r"""in every world that meets Assumption~\ref{as:budget} ($\delta+\eta$ if the budget fails with probability $\eta$).""",
  r"""in every world that meets Assumption~\ref{as:budget}."""),
 (r"""$F^{(s_{J+1})}$, in place of $\Fs$, at a level $1-\alpha_{s_{J+1}}$ that may differ by state; and \emph{valid given the
past} if $\PP\bigl(G_J(\hat q)<1-\alpha\bigr)\le\delta$.
\end{definition}

This is calibration-conditional coverage: the deployed threshold covers in all but a share $\delta$ of pasts.
""",
  r"""$F^{(s_{J+1})}$, in place of $\Fs$, at a level $1-\alpha_{s_{J+1}}$ that may differ by state; and \emph{valid given the
past} if $\PP\bigl(G_J(\hat q)<1-\alpha\bigr)\le\delta$: the deployed threshold covers in all but a share $\delta$ of pasts.
\end{definition}
"""),
 (r"""G_J(q)\;=\;\lambda-\frac{\sum_kw_k\,D_k(q)}{\sum_kw_k}+D_0(q),
\end{equation}
the identity of the introduction. Under independence $\Fs=G_J$ and $D_0=0$.""",
  r"""G_J(q)\;=\;\lambda-\frac{\sum_kw_k\,D_k(q)}{\sum_kw_k}+D_0(q).
\end{equation}
Under independence $\Fs=G_J$ and $D_0=0$."""),
 (r"""$\SD(M,\ell)$ over-covers by $\tfrac23h$ with probability at least $\tfrac12-\delta$. When $m<J$,
$h\ge\tfrac12(\alpha(M-1)\Delta/(2b))^{1/3}$.""",
  r"""$\SD(M,\ell)$ over-covers by $\tfrac23h$ with probability at least $\tfrac12-\delta$."""),
 (r"""The state's effect is the shortfall of no state: for a one-state refinement the corollary is
Theorem~\ref{thm:main}(ii) with $c_0=\varepsilon$. So the three choices recur at each refinement: ignore the shortfall,""",
  r"""So the three choices recur at each refinement: ignore the shortfall,"""),
 (r"""$P_0\bigl(\Fs(\hat q)\ge1-\alpha+\tfrac23\varepsilon\bigr)\ge\tfrac12$; and with probability at least $\tfrac12-\delta$ if
$V(\varepsilon)\le\tfrac14\alpha(1-\alpha)$.""",
  r"""$P_0\bigl(\Fs(\hat q)\ge1-\alpha+\tfrac23\varepsilon\bigr)\ge\tfrac12$."""),
])
patch(R + "sec_rest.tex", [
 (r"""All rules output a one-sided threshold at $\delta=0.1$. Baselines: split conformal; a sliding window; NexCP
\citep{barber2023}; ACI \citep{gibbs2021}; a Lepski-type window after \citet{han2024}; and PAC split conformal
\citep{vovk2012}, on all data or a window.""",
  r"""All rules output a one-sided threshold at $\delta=0.1$. Baselines: split conformal, a sliding window, NexCP, ACI, a
Lepski-type window after \citet{han2024}, and PAC split conformal on all data or a window."""),
])
patch(R + "sec_appendix.tex", [
 # the budget that can fail
 (r"""$\Fs(\hat q_w)\ge\Fs(\us)=1-\alpha$. Under Assumption~\ref{as:budget}, $\cB_w$ always holds. This is (i).""",
  r"""$\Fs(\hat q_w)\ge\Fs(\us)=1-\alpha$. Under Assumption~\ref{as:budget}, $\cB_w$ always holds; where it fails with
probability $\eta$, the rule fails with probability at most $\delta+\eta$. This is (i)."""),
 # the first form of Theorem 3(b), which the main text no longer states
 (r"""\emph{By Pinsker's inequality:} if $V(\varepsilon)\le\tfrac14\alpha(1-\alpha)$ then $\KL\le\tfrac12$, the total variation is
at most $\tfrac12$, and $P_0(A)\le\tfrac12+\delta$.""",
  r"""\emph{By Pinsker's inequality} (the first form): if $V(\varepsilon)\le\tfrac14\alpha(1-\alpha)$ then $\KL\le\tfrac12$,
the total variation is at most $\tfrac12$, and $P_0(A)\le\tfrac12+\delta$, so the over-coverage holds with probability
$\tfrac12-\delta$, for every $\delta$."""),
 (r"""cost $c_k$ on the period $k$ back, Theorem~\ref{thm:count}(b) holds when $b'V(\varepsilon)\le\alpha(1-\alpha)/4$.""",
  r"""cost $c_k$ on the period $k$ back, Theorem~\ref{thm:count}(b) holds with $b'V(\varepsilon)$ in place of $V(\varepsilon)$."""),
 (r"""(a) Apply Theorem~\ref{thm:count}(b) with the pseudo-metric $c(i,j)=\Delta_0\lvert k_i-k_j\rvert$ on lags""",
  r"""(a) Apply the first form of Theorem~\ref{thm:count}(b) with the pseudo-metric $c(i,j)=\Delta_0\lvert k_i-k_j\rvert$ on lags"""),
 (r"""$g_{J+1}+h\le\alpha/2$. If $m<J$, $m\ge\tfrac12(\alpha/(2b(M-1)^2\Delta^2))^{1/3}$ since
$\lfloor x\rfloor\ge x/2$ for $x\ge1$.""",
  r"""$g_{J+1}+h\le\alpha/2$. If $m<J$, $m\ge\tfrac12(\alpha/(2b(M-1)^2\Delta^2))^{1/3}$ since
$\lfloor x\rfloor\ge x/2$ for $x\ge1$, so $h=m(M-1)\Delta\ge\tfrac12(\alpha(M-1)\Delta/(2b))^{1/3}$: the rate of the text."""),
])
print("ok")
