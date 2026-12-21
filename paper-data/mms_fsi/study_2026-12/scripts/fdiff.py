#!/usr/bin/env python3
"""Fluid-only temporal differences on a fixed mesh (single-region pimpleFluid runs), Sonic.

Same method as tdiff.py; quantities U and p only.

Original tdiff.py docstring:
Temporal differences on a fixed mesh (error subtraction), Sonic.

  tdiff.py <out.csv> <label> run_dt1 run_dt2 ... [--time 0.4] [--exact evalExact]

For successive runs (dt halving) d_k = RMS_cells( e(dt_k) - e(dt_{k+1}) ), where e is the
pointwise error against the exact solution: on the fixed solid reference mesh this is simply
the difference of the solutions; in the fluid the exact solution is subtracted at each run's own
(moving) cell centres before differencing.  The spatial error, common to all runs on the mesh,
cancels to leading order, so d_k ~ C dt_k^q (1 - 2^-q) measures the temporal error alone.
Cell-wise RMS (uniform solid mesh; fluid cells nearly uniform), as in case/timeOrders.py.
Parallel runs are reconstructed for the requested time first.
"""
import argparse
import math
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("MMS_CASE", os.path.join(HERE, "..", "..", "case")))
import foamio  # noqa: E402

ENV = os.environ.get("MMS_ENV", os.path.join(HERE, "env.sh"))
ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("label")
ap.add_argument("runs", nargs="+")
ap.add_argument("--time", default="0.4")
ap.add_argument("--exact", required=True)
a = ap.parse_args()


def sh(cmd):
    subprocess.run(["bash", "-c", "source %s >/dev/null 2>&1; %s" % (ENV, cmd)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def entry(path, patch, key):
    txt = open(path).read()
    b = txt.index("boundaryField")
    k = re.compile(r"\b" + patch + r"\b\s*\{").search(txt, b).end()
    seg = txt[k:]
    m = re.search(r"\b" + key + r"\s+nonuniform\s+List<\w+>\s*", seg)
    v, _ = foamio._parse_list(seg, m.end())
    return v


def labels(path):
    txt = open(path).read()
    k = re.search(r"\n(\d+)\s*\(", txt)
    n = int(k.group(1))
    return np.array(txt[k.end():].split(")")[0].split(), dtype=int)[:n]


def patch_range(boundary, patch):
    txt = open(boundary).read()
    m = re.search(r"\b" + patch + r"\b\s*\{[^}]*?nFaces\s+(\d+);[^}]*?startFace\s+(\d+);", txt, re.S)
    return int(m.group(2)), int(m.group(1))


def load_serial(t):
    out = {}
    out["D"] = foamio.read_field(os.path.join(t, "solid", "D"))[:, :2]
    out["Us"] = foamio.read_field(os.path.join(t, "solid", "U"))[:, :2]
    out["intTrac"] = entry(os.path.join(t, "solid", "D"), "interface", "traction")[:, :2]
    out["C"] = foamio.read_field(os.path.join(t, "fluid", "C"))
    out["U"] = foamio.read_field(os.path.join(t, "fluid", "U"))[:, :2]
    out["p"] = foamio.read_field(os.path.join(t, "fluid", "p"))
    return out


def load(run):
    t = os.path.join(run, a.time)
    if not os.path.exists(os.path.join(t, "C")):
        sh("cd %s && postProcess -func writeCellCentres -time %s > log.cc 2>&1" % (run, a.time))
    C = foamio.read_field(os.path.join(t, "C"))
    ex = foamio.exact("fluid", [(c[0], c[1], float(a.time)) for c in C], a.exact)
    return {"U": foamio.read_field(os.path.join(t, "U"))[:, :2] - ex[:, :2],
            "p": foamio.read_field(os.path.join(t, "p")) - ex[:, 2]}


def dt_of(r):
    return float(re.search(r"_dt([0-9.e-]+)", os.path.basename(r.rstrip("/"))).group(1))


data = [load(r) for r in a.runs]
new = not os.path.exists(a.out)
with open(a.out, "a") as fh:
    if new:
        fh.write("label,time,quantity,dt_coarse,dt_fine,diff_L2,diff_Linf,order_L2\n")
    for q in ("U", "p"):
        prev = None
        for i in range(len(data) - 1):
            d = data[i][q] - data[i + 1][q]
            m = np.abs(d) if d.ndim == 1 else np.sqrt(np.sum(d ** 2, axis=1))
            l2, li = float(np.sqrt(np.mean(m ** 2))), float(np.max(m))
            o = "" if prev is None else "%.3f" % (math.log(prev / l2) / math.log(dt_of(a.runs[i]) / dt_of(a.runs[i + 1])))
            fh.write("%s,%s,%s,%g,%g,%.6e,%.6e,%s\n" % (a.label, a.time, q, dt_of(a.runs[i]), dt_of(a.runs[i + 1]), l2, li, o))
            prev = l2
print("written", a.label)
