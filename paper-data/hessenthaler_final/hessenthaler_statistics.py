#!/usr/bin/env python3
"""Tables behind sec:hessenthaler and the coupling test of sec:iterative_errors, from tip/ and steps/.
Usage: hessenthaler_statistics.py > hessenthaler_statistics.txt   (needs numpy)"""
import csv, lzma
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent
def load(f): return np.genfromtxt(lzma.open(H/f, "rt"), delimiter=",", skip_header=1)
R = {p.name[:-7]: load(f"tip/{p.name}") for p in sorted((H/"tip").glob("*.xz"))}
S = {p.name[:-7]: load(f"steps/{p.name}") for p in sorted((H/"steps").glob("*.xz"))}
def w(a, A, B): return a[(a[:, 0] >= A-1e-9) & (a[:, 0] <= B+1e-9)]
def m(k, A, B): return w(R[k], A, B)[:, 1].mean()
def p2p(k, A, B): return np.ptp(w(R[k], A, B)[:, 1])
print("mean tip u_y (mm) over t = 40-45 s and 25-45 s; peak to peak (mm) over 25-45 s and 40-45 s")
for k in R: print(f"{k:20s} {m(k,40,45):.4f} {m(k,25,45):.4f}  {p2p(k,25,45):.3f} {p2p(k,40,45):.2e}")
print("\nchanges between fluid meshes, 40-45 s: L1->L2 %+.3f mm (%+.1f%%), L2->L3 %+.3f mm (%+.1f%%); repeat of L2 -> L3 %+.3f mm (%+.1f%%); repeat of L2 - L2 %+.3f mm" % (
    m("L2",40,45)-m("L1",40,45), 100*(m("L2",40,45)/m("L1",40,45)-1), m("L3",40,45)-m("L2",40,45), 100*(m("L3",40,45)/m("L2",40,45)-1),
    m("L3",40,45)-m("L2_repeat",40,45), 100*(m("L3",40,45)/m("L2_repeat",40,45)-1), m("L2_repeat",40,45)-m("L2",40,45)))
print("\nsolid mesh on L2 (same machine), fine - reported and coarse - reported (mm)")
for A, B in ((25, 30), (30, 35), (35, 40), (40, 45), (25, 45)):
    r = m("L2_repeat", A, B); a, b = m("L2_solid_24x16x130", A, B)-r, m("L2_solid_6x4x33", A, B)-r; print(f"{A}-{B} s: {a:+.3f} ({100*a/r:+.1f}%)  {b:+.3f} ({100*b/r:+.1f}%)")
print("\ncoupling: iterations per step over the run and over 40-45 s, steps at the limit (60) over the run and over 40-45 s; r1, r2 (median, max) of the latter")
for k, a in S.items():
    q = w(a, 40, 45); c = q[q[:, 1] >= 60]
    print(f"{k:20s} {a[:,1].mean():.2f} {q[:,1].mean():.2f}  {(a[:,1] >= 60).sum()} {len(c)}"+(f"  r1 {np.median(c[:,2]):.1e} {c[:,2].max():.1e}  r2 {np.median(c[:,3]):.1e} {c[:,3].max():.1e}" if len(c) else ""))
e, a = S["L2_either"], S["L2_repeat"]; q = e[e[:, 0] > 1+1e-9]
print(f"\neither-measure test, steps after t = 1 s: {len(q)}, accepted with r1 > 1e-4: {(q[:,2] > 1e-4).sum()}, r1 median {np.median(q[:,2]):.2e}, r2 median {np.median(q[:,3]):.1e}; all-measure: {(a[:,2] > 1e-4).sum()} of {len(a)}")
print("largest difference of the tip (mm): either - all-measure (same machine); repeat - first run of the all-measure calculation (two machines)")
t = R["L2"][:, 0]; y = lambda k: np.interp(t, R[k][:, 0], R[k][:, 1])
for A, B in ((1, 2), (2, 5), (5, 10), (10, 15), (15, 20), (5, 20)):
    i = (t >= A-1e-9) & (t <= B+1e-9); d = (y("L2_either")-y("L2_repeat"))[i]; j = abs(d).argmax(); print(f"{A}-{B} s: {abs(d[j]):.3f} ({100*abs(d[j])/y('L2_repeat')[i][j]:.2f}%)   {abs(y('L2_repeat')-y('L2'))[i].max():.4f}")
print("\nt = 30-80 s: mean, trend (mm per 50 s, with standard error, from 5 s means), peak to peak; change over the last second at 80 s (%)")
for k in ("L2_repeat", "L2_either"):
    b = np.array([m(k, A, A+5) for A in range(30, 80, 5)]); f, c = np.polyfit(np.arange(32.5, 80, 5), b, 1, cov=True); v = np.interp([79, 80], R[k][:, 0], R[k][:, 1])
    print(f"{k:12s} {m(k,30,80):.3f}  {50*f[0]:+.2f} +- {50*c[0,0]**.5:.2f}  {p2p(k,30,80):.3f}  {100*abs(v[1]/v[0]-1):.3f}")
