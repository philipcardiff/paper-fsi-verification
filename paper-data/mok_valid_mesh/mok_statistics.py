#!/usr/bin/env python3
"""Tables behind sec:mok: statistics of the present runs and of the Kratos runs with a zero velocity gradient at the outlet, their
differences, changes between meshes, observed orders and provisional GCIs (Section sec:convergence_method), and the sensitivities.
Peak and trough: means of the per-period extremes over t = 20-70 s; mean: time mean. Usage: mok_statistics.py > mok_statistics.txt"""
import csv, math
from pathlib import Path
H = Path(__file__).resolve().parent; K = H.parent/"kratos_mok_lid_driven_cavity/runs"
Q = ("peak", "trough", "mean"); T0, T1, P = 20.0, 70.0, 5.0; N = (16, 32, 64, 96, 128)
PUBLISHED = dict(peak=(0.2695, 0.2769), trough=(0.1967, 0.1967), mean=(0.2321, 0.2466))   # group B
def ours(n): return [tuple(map(float, l.split(","))) for l in (H/f"histories/history_{n}.csv").open() if l[0] != "#"]
def kratos(n): return [(float(r["time"]), float(r["uy_mid"])) for r in csv.DictReader((K/n/"history.csv").open())]
def stats(c):
    pk, tr, s = [], [], T0
    while s+P <= T1+1e-9:
        w = [u for t, u in c if s <= t < s+P]; pk.append(max(w)); tr.append(min(w)); s += P
    i, m = 0, 0.0
    for j in range(2001):
        t = T0+(T1-T0)*j/2000
        while i < len(c)-2 and c[i+1][0] < t: i += 1
        (a, u), (b, v) = c[i], c[i+1]; m += (u+(v-u)*(t-a)/(b-a))/2001
    return dict(peak=sum(pk)/len(pk), trough=sum(tr)/len(tr), mean=m)
def order(x, r=2.0):
    a, b, c = x
    if (b-a)*(c-b) <= 0 or abs(c-b) >= abs(b-a): return "no order (changes not monotone and decreasing)"
    p = math.log((b-a)/(c-b), r); return f"order {p:.2f}, provisional GCI {125*abs((c-b)/(r**p-1)/c):.2f}%"
o = {n: stats(ours(f"n{n}")) for n in N}
k = {n: stats(kratos(f"n{n:03d}_dt{'0.025' if n == 96 else '0.0125'}_sy2_outletzgxy_fixopen")) for n in N}
print("mesh, present peak trough mean, Kratos peak trough mean, Kratos/present-1 (%)")
for n in N: print(f"{n:4d}  "+" ".join(f"{o[n][q]:.6f}" for q in Q)+"   "+" ".join(f"{k[n][q]:.6f}" for q in Q)+"   "+" ".join(f"{100*(k[n][q]/o[n][q]-1):+.2f}" for q in Q))
for q in Q:
    print(f"\n{q}: present, changes in % of the 96^2 peak: "+", ".join(f"{a}->{b} {100*(o[b][q]-o[a][q])/o[96]['peak']:+.2f}" for a, b in zip(N, N[1:])))
    print("   present 32/64/128:", order([o[n][q] for n in (32, 64, 128)]))
    print("   Kratos (dt = 0.0125 s), changes in %: "+", ".join(f"{a}->{b} {100*(k[b][q]/k[a][q]-1):+.2f}" for a, b in ((16, 32), (32, 64), (64, 128))))
    for s in ((16, 32, 64), (32, 64, 128)): print(f"   Kratos {s}:", order([k[n][q] for n in s]))
    lo, hi = PUBLISHED[q]; print(f"   against the published group-B range {lo}-{hi}: Kratos 128^2 {100*(k[128][q]/lo-1):+.1f}/{100*(k[128][q]/hi-1):+.1f}%, present 128^2 {100*(o[128][q]/lo-1):+.1f}/{100*(o[128][q]/hi-1):+.1f}%")
print("\nKratos, 32^2, dt = 0.1 s:", stats(kratos("n032_dt0.1_sy2_outletzgxy_fixopen")))
print("Kratos tutorial example (moving openings), peak: fixing the openings raises it by (%)", ", ".join(f"{n}: {100*(stats(kratos(f'n{n:03d}_dt{d}_sy2_fixopen'))['peak']/stats(kratos(f'n{n:03d}_dt{d}_sy2'))['peak']-1):.1f}" for n, d in zip(N, ("0.2", "0.1", "0.05", "0.025", "0.0125"))))
print("\nsensitivities: difference in m (peak, trough, mean); largest in % of the peak; iterations mean/max; steps with r1 > 1e-5")
for a, b in (("n64_dt0.1", "n64"), ("n64_dt0.025", "n64"), ("n64_aitken", "n64"), ("n64_either", "n64"), ("n64_standard_solid", "n64"), ("n32_standard_solid", "n32"), ("n64_loose_fluid", "n64"),
             ("n64_motion_all_boundaries", "n64_loose_fluid"), ("n64_motion_fixed_walls", "n64_loose_fluid"), ("n128_tight", "n128")):
    x, y = stats(ours(a)), stats(ours(b)); c = list(csv.DictReader((H/f"coupling/coupling_{a}.csv").open())); it = [int(r["iterations"]) for r in c]
    print(f"{a} - {b}: "+" ".join(f"{x[q]-y[q]:+.1e}" for q in Q)+f"; {100*max(abs(x[q]-y[q]) for q in Q)/y['peak']:.4f}%; {sum(it)/len(it):.2f}/{max(it)}; {sum(float(r['r1_last']) > 1e-5 for r in c)} of {len(c)}")
