#!/usr/bin/env python3
"""Mesh-solver, coupling and solid-solver statistics of one solids4foam run directory (one CSV row).
usage: stats.py <label> <run dir> <coupling limit>
mesh solve: one line 'Solving for cellMotionU[xy]'; solves with zero initial residual are left out."""
import re, sys
lab, d, lim = sys.argv[1], sys.argv[2], int(sys.argv[3])
ms = re.compile(rb"Solving for cellMotionU\w+, Initial residual = (\S+), Final residual = (\S+), No Iterations (\d+)")
n = one = tot = mx = atmax = 0; rmax = 0.0; r0 = 0
its = {}; t = k = None; last = {}; floor = 0; fl = set(); solid = {}; bad = 0; r = [None]*3; pimple = 0; warn = 0
for line in open(d + "/log.solids4Foam", "rb"):
    if b"cellMotionU" in line:
        m = ms.search(line)
        if m:
            if float(m[1]) == 0: r0 += 1; continue
            i = int(m[3]); n += 1; one += i == 1; tot += i; mx = max(mx, i); atmax += i >= 100; rmax = max(rmax, float(m[2]))
    elif line.startswith(b"Time = "):
        m = re.match(rb"Time = (\S+), iteration: (\d+)", line)
        if m: t, k = m[1], int(m[2]); its[t] = max(its.get(t, 0), k)
        else: t = line.split()[2]   # start of a step; its first residuals precede 'iteration: 1'
    elif line.startswith(b"FSI combined residual"): r[0] = float(line.split()[-1])
    elif line.startswith(b"FSI absolute residual"):
        r[1] = float(line.split()[-1]); last[t] = (r[0], r[1])
    elif b"accepted by outerCorrAbsoluteTolerance" in line: floor += 1; fl.add(t)
    elif b"Converged - " in line:
        s = line.split(b"Converged - ")[1].decode().strip(); solid[s] = solid.get(s, 0) + 1
    elif b"PIMPLE: not converged" in line: pimple += 1
    elif b"FATAL" in line or b" nan" in line.lower(): bad += 1
    elif b"Maximum iterations reached" in line: warn += 1
c = {a: b for a, b in its.items()}
v = list(c.values()) or [0]
t0 = 10.0 if "cavity" in lab else 0.0   # the cavity is coupled from t = 10 s
use = [a for a in last if a and float(a) > t0]
fr = [last[a][0] for a in use if a not in fl]; fa = [last[a][1] for a in use if a in fl]
print(",".join(str(x) for x in (lab, n, one, f"{tot/max(n,1):.2f}", mx, atmax, f"{rmax:.2e}", r0, len(v), f"{sum(v)/len(v):.2f}", max(v),
      sum(x >= lim for x in v), floor, f"{max(fr or [0]):.2e}", f"{max(fa or [0]):.2e}", "; ".join(f"{a} {b}" for a, b in sorted(solid.items())), pimple, warn, bad)))
