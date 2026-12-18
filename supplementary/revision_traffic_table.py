"""Formats the fifth run's results (traffic_checks.json, written by the hashed checks) as a table body. Formatting only.
Usage: python revision_traffic_table.py TRAFFIC_DIR OUT
"""
import json
import os
import sys

R, OUT = sys.argv[1:3]
o = json.load(open(os.path.join(R, "traffic_checks.json")))
cols = ["pooled", "offset_lo", "offset_hi", "state"]
rows = [("sensors that qualify", [str(o["qualifying"][c]) for c in cols])]
for lab, head in (("good", "after a good day"), ("bad", "after a bad day")):
    g = [o[f"{c}_{lab}"] for c in cols]
    rows += [(f"\\emph{{{head}}}: days certified", [f"{100 * x['share_certified']:.0f}\\%" for x in g]),
             ("\\quad promise (median)", [f"{x['promise_median']:.2f}" for x in g]),
             ("\\quad coverage", [f"{x['coverage']:.3f}" for x in g]),
             ("\\quad sensors' margin: median", [f"${x['margin_median']:+.3f}$" for x in g]),
             ("\\quad sensors below / significantly", [f"{x['below']} / {x['significantly_below']} of {x['sensors']}" for x in g])]
with open(os.path.join(OUT, "tab_traffic_body.tex"), "w") as fh:
    for lab, vals in rows:
        fh.write(lab + " & " + " & ".join(vals) + "\\\\\n")
with open(os.path.join(OUT, "tab_traffic_checks_body.tex"), "w") as fh:
    c, p = o["checks"], o["predictions"]
    fh.write(f"T1 & given the state, significantly below after good days & $\\le5\\%$ & {100 * c['T1']['value']:.1f}\\% & {'met' if c['T1']['met'] else 'not met'}\\\\\n")
    fh.write(f"T2 & given the state, significantly below after bad days & $\\le5\\%$ & {100 * c['T2']['value']:.1f}\\% & {'met' if c['T2']['met'] else 'not met'}\\\\\n")
    fh.write(f"T3 & offset (lower promise), significantly below after bad days & $\\le5\\%$ & {100 * c['T3']['value']:.1f}\\% & {'met' if c['T3']['met'] else 'not met'}\\\\\n")
    fh.write(f"P1 & ignored: below $0.8$ after bad days, less after good days & $\\ge10$ points & {100 * p['P1']['value']:.1f} points & {'met' if p['P1']['met'] else 'not met'}\\\\\n")
    fh.write(f"P2 & bad days certified: given the state, against the offset & smaller & {100 * p['P2']['state']:.0f}\\% vs {100 * p['P2']['offset_lo']:.0f}\\% & {'met' if p['P2']['met'] else 'not met'}\\\\\n")
    fh.write(f"P3 & margin on the first good day after a bad one, against 8--30 days after & lower & {p['P3']['first_good_day']:.3f} vs {p['P3']['days_8_30']:.3f} & {'met' if p['P3']['met'] else 'not met'}\\\\\n")
print(open(os.path.join(OUT, "tab_traffic_body.tex")).read())
print(open(os.path.join(OUT, "tab_traffic_checks_body.tex")).read())
