#!/usr/bin/env python3
"""Collect the MMS revision runs into CSV files (Sonic).

  collect.py [runs_dir] [out_dir]

out_dir/errors.csv      series,n,dt,variant,cpl,time,<all mmsFsiErrors columns>  at t = 0.1, 0.2, 0.3, 0.4
out_dir/coupling.csv    series,n,dt,steps,mean_it,max_it,steps_at_max,max_final_r1,max_final_r2,wall_s,np
out_dir/history/<series>__<case>.dat   copy of errors.dat (every step)
"""
import csv
import os
import re
import shutil
import sys

ROOT = os.environ.get("MMS_ROOT", ".")  # directory that holds runs/
runs = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "runs")
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "collected")
os.makedirs(os.path.join(out, "history"), exist_ok=True)

re_t = re.compile(r"^Time = ([0-9.eE+-]+)\s*$")
re_r1 = re.compile(r"FSI relative residual1 norm for interface \d+: ([0-9.eE+-]+)")
re_r2 = re.compile(r"FSI residual2 norm for interface \d+: ([0-9.eE+-]+)")

err_rows, cpl_rows, names = [], [], None
for series in sorted(os.listdir(runs)):
    sd = os.path.join(runs, series)
    if not os.path.isdir(sd):
        continue
    for case in sorted(os.listdir(sd)):
        d = os.path.join(sd, case)
        if not os.path.exists(os.path.join(d, "DONE")):
            continue
        m = re.match(r"n(\d+)_dt([0-9.e-]+)", case)
        n, dt = int(m.group(1)), float(m.group(2))
        args = open(os.path.join(d, "ARGS")).read()
        variant = re.search(r"--variant (\w+)", args).group(1)
        cpl = re.search(r"--coupling (\w+)", args).group(1)
        np_ = int(re.search(r"--np (\d+)", args).group(1))
        f = os.path.join(d, "postProcessing", "mmsFsiErrors", "errors.dat")
        lines = open(f).read().splitlines()
        nm = lines[0].lstrip("#").split()
        if names is None:
            names = nm
        shutil.copy(f, os.path.join(out, "history", "%s__%s.dat" % (series, case)))
        for l in lines[1:]:
            v = l.split()
            if not v:
                continue
            t = float(v[0])
            if any(abs(t - T) < 1e-9 for T in (0.1, 0.2, 0.3, 0.4)):
                row = dict(zip(nm, v))
                err_rows.append([series, n, dt, variant, cpl, "%g" % t] + [row.get(c, "") for c in names[1:]])
        # coupling statistics from the solver log
        steps, cur, r1, r2 = [], None, None, None
        with open(os.path.join(d, "log.solids4Foam"), errors="replace") as fh:
            for l in fh:
                mt = re_t.match(l)
                if mt:
                    if cur is not None:
                        steps.append(cur)
                    cur = [0, None, None]
                    continue
                if cur is None:
                    continue
                m1 = re_r1.search(l)
                if m1:
                    cur[0] += 1
                    cur[1] = float(m1.group(1))
                    continue
                m2 = re_r2.search(l)
                if m2:
                    cur[2] = float(m2.group(1))
        if cur is not None:
            steps.append(cur)
        its = [s[0] for s in steps if s[0] > 0]
        nmax = int(re.search(r"--nOuterCorr (\d+)", args).group(1)) if "--nOuterCorr" in args else 200
        wall = ""
        tl = os.path.join(d, "time.log")
        if os.path.exists(tl):
            mm = re.search(r"real\s+([0-9.]+)", open(tl).read())
            wall = mm.group(1) if mm else ""
        cpl_rows.append([series, n, dt, len(its), "%.1f" % (sum(its) / max(1, len(its))), max(its or [0]),
                         sum(1 for i in its if i >= nmax),
                         "%.2e" % max([s[1] for s in steps if s[1] is not None] or [0]),
                         "%.2e" % max([s[2] for s in steps if s[2] is not None] or [0]), wall, np_])

with open(os.path.join(out, "errors.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["series", "n", "dt", "variant", "coupling", "time"] + names[1:])
    w.writerows(err_rows)
with open(os.path.join(out, "coupling.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["series", "n", "dt", "steps", "mean_iterations", "max_iterations", "steps_at_nOuterCorr",
                "max_final_residual1", "max_final_residual2", "wall_s", "ranks"])
    w.writerows(cpl_rows)
print(len(cpl_rows), "runs collected")
