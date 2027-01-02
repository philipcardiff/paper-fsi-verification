#!/usr/bin/env python3
"""L2 errors at t = 0.4 and coupling/outer iterations of the MMS runs. usage: errors.py <runs/mms> <out.csv>"""
import csv, re, sys
from pathlib import Path
Q = ["U_L2", "p_L2", "D_L2", "Us_L2", "intTrac_L2"]; rows = []
for c in "RA":
    for k in ("rc1e-3", "rc1e-4", "rc1e-5", "rc1e-6", "rc1e-7", "o1"):
        d = Path(sys.argv[1])/f"{c}_{k}"; L = (d/"postProcessing/mmsFsiErrors/errors.dat").read_text().splitlines(); v = dict(zip(L[0].lstrip("#").split(), map(float, L[-1].split())))
        g = (d/"log.solids4Foam").read_text(errors="replace"); S = re.split(r"\nTime = [^\s,]+\n", g)[1:]
        it = [len(re.findall(r"FSI relative residual1 norm", x)) for x in S]; po = [int(x) for x in re.findall(r"PIMPLE: converged in (\d+)", g)]
        rows.append(dict(coupling=c, control=k, time=v["time"], **{q: v[q] for q in Q}, it_mean=sum(it)/len(it), it_max=max(it), outer_mean=sum(po)/len(po) if po else 1, outer_max=max(po) if po else 1, not_converged=g.count("PIMPLE: not converged")))
with open(sys.argv[2], "w", newline="") as f: w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
for c in "RA":
    R = [r for r in rows if r["coupling"] == c]; b = R[2]
    for r in R: print(c, r["control"], " ".join("%.5e (%+.3f%%)" % (r[q], 100*(r[q]/b[q]-1)) for q in Q), "it %.1f/%d outer %.2f/%d nc %d" % (r["it_mean"], r["it_max"], r["outer_mean"], r["outer_max"], r["not_converged"]))
    for name, T in (("tolerances", R[:5]), ("with single", R)): print("   spread %", name, {q: round(100*(max(r[q] for r in T)/min(r[q] for r in T)-1), 3) for q in Q})
