#!/usr/bin/env python3
"""BDF1 against BDF2, share of the published gap, and differences from the published values. usage: compare.py > summary.txt"""
import csv, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; P = HERE.parent
def last(p): return list(csv.DictReader(open(p)))[-1]
K = ("ur_max_A_m", "uz_min_A_m", "t_arrival_A_s", "t_ur_max_A_s", "ur_min_late_A_m")
def f(r): return {k: float(r[k]) if r.get(k) not in (None, "") else math.nan for k in K}
R = {"L1 BDF2 2.5e-5": f(last(P/"quarter_tube/L1F0/qoi.csv")), "L1 BDF2 1.25e-5": f(last(P/"quarter_tube/L1F0h/qoi.csv")), "L2 BDF2 1.25e-5": f(last(P/"quarter_tube/L2F0/qoi.csv")), "L4 BDF2": f(last(P/"quarter_tube/L4F0/qoi.csv"))}
for w in ("W3", "W3euler", "W4"): R[w+" paper"] = f(last(P/f"wedge/{w}/qoi.csv"))
for a in (HERE/"quarter_tube_qoi.csv", HERE/"wedge_qoi.csv"):
    for r in csv.DictReader(open(a)): R[r.get("run") or r.get("case")] = f(r)
for n, r in R.items(): print("%-24s" % n, "ur %.5f uz %.5f tarr %.3f tpk %.3f late %.5f" % tuple(1e3*r[k] for k in K))
T, L, E = 1.5694e-4, 1.194e-4, 1.242e-4; B = R["L4 BDF2"]["ur_max_A_m"]; u = lambda n: R[n]["ur_max_A_m"]
print("published peaks below Tukovic: %.1f %.1f %%; below L4: %.1f %.1f %%; L4 above Tukovic %.2f %%" % tuple(100*x for x in (1-L/T, 1-E/T, 1-L/B, 1-E/B, B/T-1)))
pairs = [("L1", "L1_bdf1_1e-4", "L1_bdf2_1e-4", "L1 BDF2 2.5e-5"), ("L2", "L2_bdf1_1e-4", "L2_bdf2_1e-4", "L2 BDF2 1.25e-5"), ("W3", "W3_bdf1_1e-4", "W3_bdf2_1e-4", "W3 paper"), ("W4", "W4_bdf1_1e-4", "W4_bdf2_1e-4", "W4 paper")]
for n, a, b, c in pairs:
    if a not in R: continue
    print(f"== {n}: BDF1 1e-4 peak {1e3*u(a):.5f}: vs Lozovskiy {100*(u(a)/L-1):+.2f}%, vs Eken {100*(u(a)/E-1):+.2f}%; trough vs L {100*(R[a]['uz_min_A_m']/-7.40e-5-1):+.1f}%, vs E {100*(R[a]['uz_min_A_m']/-7.94e-5-1):+.1f}%")
    for lab, q in (("same step", b), ("reported", c)):
        if q not in R: continue
        d = u(q)-u(a); print(f"   drop from BDF2 {lab}: {1e3*d:.5f} mm ({100*d/u(q):.1f}%); share of gap to L4: L {100*d/(B-L):.0f}%, E {100*d/(B-E):.0f}%; to Tukovic: L {100*d/(T-L):.0f}%, E {100*d/(T-E):.0f}%")
def seq(names, ref, lab):
    v = [u(n) for n in names if n in R]; print(lab, "peaks", [round(1e3*x, 5) for x in v], "vs", ref, [f"{100*(x/u(ref)-1):+.2f}%" for x in v], "orders", [round(math.log2((v[i+1]-v[i])/(v[i+2]-v[i+1])), 2) for i in range(len(v)-2)])
S = ("1e-4", "5e-5", "2.5e-5", "1.25e-5")
seq([f"L1_bdf1_{s}" for s in S], "L1 BDF2 1.25e-5", "L1 BDF1"); seq([f"L1_bdf1_{s}" for s in S], "L1 BDF2 2.5e-5", "L1 BDF1"); seq([f"W3_bdf1_{s}" for s in S], "W3 paper", "W3 BDF1")
if "L1_hooke_bdf1_1e-4" in R and "L1_hooke_bdf2_2.5e-5" in R: print("BDF2 (reported step) over BDF1 1e-4 on L1: Hookean %+.1f%%, StVK %+.1f%%" % (100*(u("L1_hooke_bdf2_2.5e-5")/u("L1_hooke_bdf1_1e-4")-1), 100*(u("L1 BDF2 2.5e-5")/u("L1_bdf1_1e-4")-1)))
