import re, sys
old_aux, new_aux, notes_aux, out = sys.argv[1:5]
def labels(path):
    d = {}
    for m in re.finditer(r"\\newlabel\{([^}]*)\}\{\{([^{}]*)\}\{(\d+)\}", open(path, errors="ignore").read()):
        if "@" in m.group(1): continue
        d.setdefault(m.group(1), m.group(2))
    return d
old, new, notes = labels(old_aux), labels(new_aux), labels(notes_aux)
KIND = {"fig": "Figure", "tab": "Table", "sec": "Section", "app": "Appendix", "thm": "Theorem", "cor": "Corollary", "prop": "Proposition", "lem": "Lemma",
        "def": "Definition", "rem": "Remark", "as": "Assumption"}
def kind(lab, num):
    k = KIND.get(lab.split(":")[0])
    if k in ("Section", "Appendix"):
        k = "Appendix" if re.match(r"^[A-Z](\.|$)", num) else "Section"
    return k
A, T, M, NEW = [], [], [], []
for lab, num in old.items():
    k = lab.split(":")[0]
    if k not in KIND: continue
    if lab in new:
        if new[lab] != num:
            row = f"| {kind(lab, num)} {num} | {kind(lab, new[lab])} {new[lab]} | `{lab}` |"
            (A if k in ("fig", "tab", "sec", "app") else T).append(row)
    elif lab in notes:
        kk = "Section" if lab == "sec:rm" else kind(lab, num)
        M.append(f"| {kk} {num} | {kk} {notes[lab]} | `{lab}` |")
    else:
        M.append(f"| {kind(lab, num)} {num} | merged or removed (see the notes for authors) | `{lab}` |")
for lab, num in new.items():
    if lab not in old and lab.split(":")[0] in ("fig", "tab", "thm", "cor", "prop", "lem", "def"):
        NEW.append(f"| {kind(lab, num)} {num} | `{lab}` |")
doc = ["# Numbering: the round-6 paper against the current paper", "",
       "The old Theorem 3 (converse) is part (b) of Theorem 3 (what past is needed), so the old Theorems 4 to 8 are one lower;",
       "old Theorem 9 (relative magnitudes) is N1 in the supplementary notes. Labels are those of the LaTeX source.", "",
       "## Sections, tables and figures", "", "| Was (round 6) | Is now | Label |", "|---|---|---|", *A, "",
       "## Theorems, propositions, lemmas, remarks", "", "| Was (round 6) | Is now | Label |", "|---|---|---|", *T, "",
       "## Moved to the supplementary notes, merged or removed", "", "| Was (round 6) | Now | Label |", "|---|---|---|", *M, "",
       "## New since round 6", "", "| Is now | Label |", "|---|---|", *NEW, ""]
open(out, "w").write("\n".join(doc))
print(len(A), len(T), len(M), len(NEW))
