#!/usr/bin/env python3
"""Spatial errors with the temporal error removed by field-wise Richardson extrapolation (Sonic).

  sextrap.py <out.csv> <label> <exact> run_dt run_dt2 [run_dt run_dt2 ...]   (pairs, coarse mesh first)

For each mesh, e(dt) and e(dt/2) are the pointwise error fields against the exact solution at t = 0.4
(fluid at each run's own cell centres, solid on the reference mesh, interface traction on the solid
interface faces).  Assuming second order in time (verified separately by tdiff.py),
e_h = e(dt/2) + (e(dt/2) - e(dt))/3 removes the leading temporal error field.  Norms: fluid
volume-weighted RMS (cell volumes at t = 0.4), solid and interface unweighted RMS (uniform reference
mesh), i.e. the L2 norms of the mmsFsiErrors function object.
Writes label,n,dt,quantity,L2_dt,L2_dt2,L2_extrap,Linf_extrap.
"""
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
T = "0.4"
out, label, exe = sys.argv[1:4]
runs = sys.argv[4:]
assert len(runs) % 2 == 0


def sh(cmd):
    subprocess.run(["bash", "-c", "source %s >/dev/null 2>&1; %s" % (ENV, cmd)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def labels(path):
    txt = open(path).read()
    k = re.search(r"\n(\d+)\s*\(", txt)
    n = int(k.group(1))
    return np.array(txt[k.end():].split(")")[0].split(), dtype=int)[:n]


def patch_range(boundary, patch):
    txt = open(boundary).read()
    m = re.search(r"\b" + patch + r"\b\s*\{[^}]*?nFaces\s+(\d+);[^}]*?startFace\s+(\d+);", txt, re.S)
    return int(m.group(2)), int(m.group(1))


def entry(path, patch, key):
    txt = open(path).read()
    b = txt.index("boundaryField")
    k = re.compile(r"\b" + patch + r"\b\s*\{").search(txt, b).end()
    seg = txt[k:]
    m = re.search(r"\b" + key + r"\s+nonuniform\s+List<\w+>\s*", seg)
    v, _ = foamio._parse_list(seg, m.end())
    return v


def load_one(t):
    o = {}
    o["D"] = foamio.read_field(os.path.join(t, "solid", "D"))[:, :2]
    o["Us"] = foamio.read_field(os.path.join(t, "solid", "U"))[:, :2]
    o["intTrac"] = entry(os.path.join(t, "solid", "D"), "interface", "traction")[:, :2]
    o["C"] = foamio.read_field(os.path.join(t, "fluid", "C"))[:, :2]
    o["V"] = foamio.read_field(os.path.join(t, "fluid", "V"))
    o["U"] = foamio.read_field(os.path.join(t, "fluid", "U"))[:, :2]
    o["p"] = foamio.read_field(os.path.join(t, "fluid", "p"))
    return o


def load(run, n):
    procs = sorted([d for d in os.listdir(run) if d.startswith("processor")], key=lambda d: int(d[9:]))
    if not procs:
        if not os.path.exists(os.path.join(run, T, "fluid", "V")):
            sh("cd %s && postProcess -funcs '(writeCellCentres writeCellVolumes)' -region fluid -time %s "
               "> log.ccv 2>&1" % (run, T))
        f = load_one(os.path.join(run, T))
    else:
        if not os.path.exists(os.path.join(run, procs[0], T, "fluid", "V")):
            sh("cd %s && mpirun -np %d postProcess -funcs '(writeCellCentres writeCellVolumes)' -region fluid "
               "-time %s -parallel > log.ccv 2>&1" % (run, len(procs), T))
        parts = []
        for pr in procs:
            pd = os.path.join(run, pr)
            o = load_one(os.path.join(pd, T))
            o["cf"] = labels(os.path.join(pd, "constant", "fluid", "polyMesh", "cellProcAddressing"))
            o["cs"] = labels(os.path.join(pd, "constant", "solid", "polyMesh", "cellProcAddressing"))
            fpa = labels(os.path.join(pd, "constant", "solid", "polyMesh", "faceProcAddressing"))
            st, nf = patch_range(os.path.join(pd, "constant", "solid", "polyMesh", "boundary"), "interface")
            o["fi"] = np.abs(fpa[st:st + nf]) - 1
            parts.append(o)
        f = {}
        for key, idx in (("C", "cf"), ("V", "cf"), ("U", "cf"), ("p", "cf"), ("D", "cs"), ("Us", "cs"),
                         ("intTrac", "fi")):
            ids = np.concatenate([o[idx] for o in parts if len(o[key])])
            val = np.concatenate([o[key] for o in parts if len(o[key])])
            f[key] = val[np.argsort(ids)]
    # errors
    ex = foamio.exact("fluid", [(c[0], c[1], float(T)) for c in f["C"]], exe)
    e = {"w_fluid": f["V"]}
    e["U"] = f["U"] - ex[:, :2]
    e["p"] = f["p"] - ex[:, 2]
    nys = n // 4
    dx, dy = 2.0 / n, 0.5 / nys
    cells = [((i + 0.5) * dx, 1 + (j + 0.5) * dy, float(T)) for j in range(nys) for i in range(n)]
    exs = foamio.exact("solid", cells, exe)
    e["D"] = f["D"] - exs[:, :2]
    e["Us"] = f["Us"] - exs[:, 2:4]
    exi = foamio.exact("interface", [((i + 0.5) * dx, float(T)) for i in range(n)], exe)
    # applied traction on the solid = -(exact fluid traction) (see mmsFsiErrorsFunctionObject.C)
    e["intTrac"] = f["intTrac"] + exi[:, 2:4]
    return e


def norm(v, w=None):
    m = np.abs(v) if v.ndim == 1 else np.sqrt(np.sum(v ** 2, axis=1))
    l2 = math.sqrt(np.sum(w * m ** 2) / np.sum(w)) if w is not None else math.sqrt(np.mean(m ** 2))
    return l2, float(np.max(m))


new = not os.path.exists(out)
with open(out, "a") as fh:
    if new:
        fh.write("label,n,dt,quantity,L2_dt,L2_dt2,L2_extrap,Linf_extrap\n")
    for k in range(0, len(runs), 2):
        r1, r2 = runs[k], runs[k + 1]
        n = int(re.search(r"/n(\d+)_dt", r1).group(1))
        dt = float(re.search(r"_dt([0-9.e-]+)", r1).group(1))
        e1, e2 = load(r1, n), load(r2, n)
        for q in ("U", "p", "D", "Us", "intTrac"):
            w = e2["w_fluid"] if q in ("U", "p") else None
            ex = e2[q] + (e2[q] - e1[q]) / 3.0
            a1 = norm(e1[q], e1["w_fluid"] if w is not None else None)[0]
            a2 = norm(e2[q], w)[0]
            l2, li = norm(ex, w)
            fh.write("%s,%d,%g,%s,%.6e,%.6e,%.6e,%.6e\n" % (label, n, dt, q, a1, a2, l2, li))
print("written", label)
