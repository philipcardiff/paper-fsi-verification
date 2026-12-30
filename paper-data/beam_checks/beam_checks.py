#!/usr/bin/env python3
"""Iterative and temporal checks of the beam (qoi_windows.txt): changes against the reported run at t = 12 s, window 11.5-12 s."""
import re
from pathlib import Path
B = Path(__file__).resolve().parent; Q = {}; k = None
for l in open(B/"qoi_windows.txt"):
    m = re.match(r"cases/beam/(?:chk/)?(\S+) t = (\S+)", l)
    if m: k = (m[1], round(float(m[2]))); Q[k] = {}
    else: p = l.split(); Q[k][p[0]] = float(p[1])
D = {"ux": 5.88017107/5.75222388-1, "Fx": 1.31910065/1.30632228-1}
for L in (1, 2):
    r = Q[(f"L{L}_fd", 12)]
    for v in ("tol4", "tol7", "dt2"):
        c = Q[(f"L{L}_{v}", 12)]; print(f"L{L} {v}: " + ", ".join(f"{q} {c[q]/r[q]-1:+.1e}" + (f" (1/{D[q]/max(abs(c[q]/r[q]-1), 1e-9):.0f} of L3-L4)" if q in D else "") for q in ("ux", "Fx", "uy", "uz", "Fy", "Fz")))
print("L3-to-L4 changes", D)
for L in (1, 2): print(f"L{L} reported: t = 5, 8, 10, 12 relative to 16 s:", [("%.1e" % (Q[(f'L{L}_fd', t)][q]/Q[(f'L{L}_fd', 16)][q]-1)) for q in ("ux", "Fx") for t in (5, 8, 10, 12)])
