#!/usr/bin/env python3
"""Residual reached by the Newton solves of the pseudo-solid mesh motion and of the solid, from solver logs. usage: mesh_motion_stats.py <log> ...
For each solve: ratio last/first residual norm, last norm, reason of convergence, iterations. 'last' = final mesh solve of each time step."""
import re, sys, statistics as S
from collections import Counter
def q(v, p): v = sorted(v); return v[min(len(v)-1, int(p*len(v)))] if v else float("nan")
for f in sys.argv[1:]:
    d = {"mesh": [], "solid": []}; last = []; kind = None; n0 = None; pend = None
    for s in open(f, errors="replace"):
        if s.startswith("Time = "):
            pass
        if "mesh motion solid model" in s: kind = "mesh"; continue
        if s.startswith("Solving the momentum equation for D"): kind = "solid"; continue
        if "SNES Function norm" in s:
            a = s.split(); i = int(a[0]); r = float(a[-1])
            if i == 0: n0 = r
            n = r; it = i; continue
        if "Nonlinear solve" in s and kind:
            why = re.search(r"due to (\S+)", s).group(1); d[kind].append((n/n0 if n0 else 0, n, why, it))
            if kind == "mesh": pend = d[kind][-1]
            continue
        if s.startswith("ExecutionTime") and pend: last.append(pend); pend = None
    print("FILE", f)
    for k, v in (("mesh, every solve", d["mesh"]), ("mesh, last solve of each step", last), ("solid, every solve", d["solid"])):
        if not v: continue
        r = [x[0] for x in v]; a = [x[1] for x in v]
        print(f"  {k}: n {len(v)}; residual ratio median {S.median(r):.3g}, 10-90% {q(r,.1):.3g}-{q(r,.9):.3g}, max {max(r):.3g}, share <= 1e-3 {sum(x<=1e-3 for x in r)/len(r):.3f};"
              f" absolute median {S.median(a):.3g}, max {max(a):.3g}; iterations {dict(Counter(x[3] for x in v).most_common(4))}; reasons {dict(Counter(x[2] for x in v))}")
