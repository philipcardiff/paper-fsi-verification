#!/usr/bin/env python3
"""Coupling statistics from fsiResiduals.dat (columns: time, outerCorrector, combined residual)
of the Gmsh v2 runs: per coupled step the number of iterations (last outerCorrector) and the
residual at acceptance (last row).  coupling_stats_v2.py NAME=CASE ... [--t0 2] [--t-end T] [--tol 1e-6] [--nmax 50]"""
import sys, glob, os
from collections import OrderedDict
args = [a for a in sys.argv[1:] if "=" in a and not a.startswith("--")]
opt = dict(a[2:].split("=") for a in sys.argv[1:] if a.startswith("--"))
t0, tend, tol, nmax = float(opt.get("t0", 2)), float(opt.get("t-end", 1e9)), float(opt.get("tol", 1e-6)), int(opt.get("nmax", 50))
print("name,coupled_steps,iter_mean,iter_max,steps_at_limit,accepted_above_tol,res_median,res_max,window_iter_mean")
for a in args:
    name, case = a.split("=", 1)
    files = sorted(glob.glob(os.path.join(case, "postProcessing", "fsiResiduals.dat*")))
    steps = OrderedDict()
    for f in files:
        for line in open(f):
            p = line.split()
            if len(p) < 3 or not p[0][0].isdigit():
                continue
            t = float(p[0])
            steps[round(t, 10)] = (int(p[1]), float(p[2]))
    sel = [(t, n, r) for t, (n, r) in steps.items() if t0 < t <= tend + 1e-9 and r > 0]
    its = [n for _, n, _ in sel]; res = sorted(r for *_, r in sel)
    win = [n for t, n, _ in sel if t > tend - 1.0]
    print(f"{name},{len(sel)},{sum(its)/len(its):.3f},{max(its)},{sum(1 for n in its if n >= nmax)},"
          f"{sum(1 for r in res if r > tol)},{res[len(res)//2]:.3g},{res[-1]:.3g},{sum(win)/max(1,len(win)):.3f}")
