"""Amplitude of the drag and lift per period in a Featflow FSI history.

Usage: python3 lift_per_period.py HISTORY.point OUT.csv

A period runs between successive upward crossings of the mean of u_y.
Columns of the file (from 1): 1 time; 5, 6 drag and lift on the beam;
7, 8 drag and lift on the cylinder; 11, 12 displacement of point A.
"""
import csv
import sys

rows = [[float(v) for v in line.split()] for line in open(sys.argv[1])
        if len(line.split()) == 12]
t = [r[0] for r in rows]
drag = [r[4] + r[6] for r in rows]
lift = [r[5] + r[7] for r in rows]
uy = [r[11] for r in rows]

mean = 0.5*(max(uy) + min(uy))
cross = [i for i in range(1, len(uy)) if uy[i-1] < mean <= uy[i]]

with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["period", "t_start_s", "t_end_s", "lift_amplitude_N_per_m",
                "lift_mean_N_per_m", "drag_amplitude_N_per_m",
                "uy_amplitude_mm"])
    for n, (a, b) in enumerate(zip(cross, cross[1:]), 1):
        def amp(q):
            return 0.5*(max(q[a:b+1]) - min(q[a:b+1]))
        mid = 0.5*(max(lift[a:b+1]) + min(lift[a:b+1]))
        row = [n, "%.4f" % t[a], "%.4f" % t[b], "%.2f" % amp(lift),
               "%.2f" % mid, "%.2f" % amp(drag), "%.3f" % (1e3*amp(uy))]
        w.writerow(row)
        print(row)
