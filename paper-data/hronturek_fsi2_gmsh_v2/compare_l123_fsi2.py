#!/usr/bin/env python3
"""FSI2 v2 L1-L3 against the paper's old Gmsh family (g123.csv) and the Featflow level-3/4 tables.
compare_l123_fsi2.py NEW_g123.csv OLD_g123.csv > fsi2_compare_l123.csv"""
import csv, sys
new = {r["name"]: r for r in csv.DictReader(open(sys.argv[1]))}
old = {r["name"]: r for r in csv.DictReader(open(sys.argv[2]))}
# Featflow FSI2 level 4 (reference) and level 3 (FeatflowFSI tables), mm, Hz, N/m
FF4 = dict(ux_midrange=-14.85, ux_amplitude=12.70, uy_midrange=1.30, uy_amplitude=81.6, frequency=1.93,
           drag_midrange=215.06, drag_amplitude=77.65, lift_amplitude=237.8)
FF3 = dict(ux_midrange=-14.48, ux_amplitude=12.45, uy_midrange=1.24, uy_amplitude=80.7, frequency=1.93,
           drag_midrange=213.05, drag_amplitude=75.74, lift_amplitude=234.8)
scale = lambda q: 1e3 if q.startswith(("ux", "uy")) else 1.0
pct = lambda a, b: 100.0 * (a - b) / abs(b)
w = csv.writer(sys.stdout)
w.writerow(["qoi", "new_L1", "new_L2", "new_L3", "old_L1", "old_L2", "old_L3",
            "new_minus_old_L1_pct", "new_minus_old_L2_pct", "new_minus_old_L3_pct",
            "Featflow_L3", "Featflow_L4", "Featflow_3to4_pct",
            "new_L1_vs_FF4_pct", "new_L2_vs_FF4_pct", "new_L3_vs_FF4_pct", "old_L3_vs_FF4_pct",
            "new_L3_vs_FF4_over_FF3to4"])
for q in FF4:
    n = [float(new[L][q]) * scale(q) for L in ("L1", "L2", "L3")]
    o = [float(old[L][q]) * scale(q) for L in ("L1", "L2", "L3")]
    d34 = pct(FF4[q], FF3[q])
    r = pct(n[2], FF4[q])
    w.writerow([q] + [f"{x:.6g}" for x in n + o] + [f"{pct(a, b):+.3f}" for a, b in zip(n, o)]
               + [FF3[q], FF4[q], f"{d34:+.2f}"] + [f"{pct(x, FF4[q]):+.2f}" for x in n]
               + [f"{pct(o[2], FF4[q]):+.2f}", f"{r / d34:.2f}" if d34 else ""])
