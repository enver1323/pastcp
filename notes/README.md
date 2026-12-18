# Revision notes for "What Past Do We Need?"

Saved from the revision chat on 18 December 2026, after the round-11 revision (the two reviews of that day).
With this folder in place, the repository holds the round-11 state of everything: the paper's sources in
`paper/`, the package at the top level, and the supplement's added scripts and their outputs in `supplementary/`.

| Path | What it holds |
|---|---|
| `notes_for_authors.md` | What changed in each round, newest first, and the decisions still open for you. |
| `responses/` | The response to each review round; `response_round11.md` is the latest. |
| `renumbering_map.md` | Where each numbered item of the round-6 version sits now. |
| `working_scripts/` | Helper scripts of the chat: the numbering map, the reviewer checks of rounds 9 and 10, and the patch and build scripts of round 11. The patches are already applied to `paper/`; they are kept as a record and refer to the chat's own folders. |

## What round 11 changed in the repository

- `paper/`: `main.tex`, `sec_intro.tex`, `sec_theory.tex`, `sec_rest.tex`, `sec_appendix.tex`, `sec_notes.tex`, two table
  bodies and `fig_evidence.pdf`. The paper builds to 41 pages, main text within 8; the notes to 14. Build `main` three
  times with pdflatex, then `notes` (it reads `main.aux`).
- `src/whatpast/bounds.py` and `tests/test_certificates.py`: the lower bound in the binary-divergence form of the revised
  Theorem 3(b), and the cap of Theorem 4.
- `supplementary/`: `revision_review_audits.py` (new; computes every number added in round 11, output in
  `results_revision/review_audits/`), `revision_state_sim2_table.py`, `figures_revision.py`, `README_revision.md`,
  the regenerated simulation table and `supplementary_notes.pdf`.

## Not here

- Data and the original supplement, which you already have. The scripts read the original supplement's `results/`
  folder and the public data files named in `supplementary/README_revision.md`.
- The compiled paper PDF; it is in the chat, and the sources here build it.
- The two withdrawn runs, and anything from the DistMatch repository.

To rerun the round-11 numbers:

    python supplementary/revision_review_audits.py <original supplement>/results <output folder> [paper]
