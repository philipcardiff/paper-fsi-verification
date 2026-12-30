#!/usr/bin/env python3
"""QoIs of the wedge and quarter-tube runs, orders, Richardson values and GCIs by the paper's rules. usage: table.py"""
import csv, math, sys
from pathlib import Path
sys.dont_write_bytecode = True
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import osc
D = H.parent
Q = [("ur_max_A_m", 1e3, "u_r,max"), ("uz_min_A_m", 1e3, "u_z,min"), ("t_arrival_A_s", 1e3, "t_arr"), ("t_ur_max_A_s", 1e3, "t(ur max)"), ("ur_min_late_A_m", 1e3, "ur late")]
def row(q, p):
    r = q if isinstance(q, dict) else next(csv.DictReader(open(q))); v = {n: s*float(r[k] or "nan") for k, s, n in Q}
    h = osc.cp.read_openfoam(str(p)); v["c_p avg"] = osc.cp.c_p(h, 4e-4)[0]; v["c_p raw"] = osc.cp.c_p(h, 0)[0]
    v["its"] = float(r.get("mean_fsi_iterations") or "nan"); v["its max"] = float(r.get("maximum_fsi_iterations") or "nan"); v["clock"] = float(r.get("clock_time_s") or "nan"); return v
R = {}
for c in sorted((D/"wedge").iterdir()): R[c.name] = row(c/"qoi.csv", c/"axis_pressure.p.xz")
for c in sorted((D/"quarter_tube").iterdir()): R["3D "+c.name] = row(c/"qoi.csv", c/"axis_pressure.p.xz")
K = list(dict.fromkeys(k for v in R.values() for k in v)); print("case,"+",".join(K))
for n, v in R.items(): print(n+","+",".join("%.6g" % v[k] if k in v else "" for k in K))
def order(a, b, c): d1, d2 = b-a, c-b; return math.log2(d1/d2) if d1*d2 > 0 and abs(d2) < abs(d1) else math.nan
def seq(names, title):
    v = [R[n] for n in names if n in R]
    if len(v) < 2: return
    print(f"\n{title}: {', '.join(n for n in names if n in R)}")
    for k in ("u_r,max", "u_z,min", "t_arr", "c_p avg", "c_p raw", "t(ur max)", "ur late"):
        x = [r.get(k, math.nan) for r in v]; o = [order(*x[i:i+3]) for i in range(len(x)-2)]; s = ""
        if o and o[-1] == o[-1]: d = (x[-1]-x[-2])/(2**o[-1]-1); s = f" | RE(p obs) {x[-1]+d:.6g} GCI {125*abs(d/x[-1]):.3f}%"
        if len(x) > 1: d = (x[-1]-x[-2])/3; s += f" | RE(p=2) {x[-1]+d:.6g} GCI {125*abs(d/x[-1]):.3f}%"
        print(f"  {k:16s} "+" ".join("%.6g" % y for y in x)+" | "+" ".join("%+.3f%%" % (100*(b-a)/abs(a)) for a, b in zip(x, x[1:]))+" | orders "+" ".join("%.2f" % y if y == y else "--" for y in o)+s)
def diff(a, b):
    if a in R and b in R: print(f"  {a} against {b}: "+", ".join("%s %+.3f%%" % (k, 100*(R[a][k]-R[b][k])/abs(R[b][k])) for k in K[:9] if k in R[a] and k in R[b] and R[a][k] == R[a][k]))
seq([f"W{i}" for i in range(1, 6)], "wedge StVK, recommended"); seq([f"3D L{i}F0" for i in range(1, 5)], "3-D")
seq(["M2d3", "W3", "M4d3"], "mesh only, dt 6.25e-6"); seq(["M2d4", "M3d4", "W4"], "mesh only, dt 3.125e-6"); seq(["M3d2", "W3", "M3d4", "M3d5"], "dt only, mesh 3"); seq(["M4d3", "W4", "M4d5"], "dt only, mesh 4"); seq(["W2", "M2d3", "M2d4"], "dt only, mesh 2")
print()
for i in range(1, 5): diff(f"3D L{i}F0", f"W{i}")
for a, b in (("W2inst", "W2"), ("W3inst", "W3"), ("W2smooth", "W2"), ("W3smooth", "W3"), ("W4", "W4hooke"), ("3D L1F0h", "3D L1F0"), ("3D L2F0h", "3D L2F0"), ("3D L3F0h", "3D L3F0"), ("3D L4F0", "W5"), ("3D L1FT", "3D L1F0"), ("3D L2FT", "3D L2F0"), ("3D L1IQ", "3D L1F0"), ("3D L2IQ", "3D L2F0"), ("M4d5", "W4")): diff(a, b)
