#!/usr/bin/env python3
"""Successive changes, observed orders, Richardson values, GCIs and differences from the
Featflow tables for Turek-Hron FSI2 on the Gmsh family (levels 1-3), from g123.csv
(window: last five full periods before t = 16 s).

    python3 compute_orders.py g123.csv > orders.csv

Rules (paper, Section 4.2): an observed order is computed only where the three values
are monotone with a decreasing change. The u_x mean and the drag amplitude have orders near
the formal value 2 (2.65 and 2.40), stable over every window of 3-5 periods before 16 s
(window_sensitivity.csv), and their temporal and iterative changes on L1 are at most a seventh
of their L2-to-L3 changes (sensitivity_L1/). They get a Richardson value (observed order) and
a GCI (F_s = 1.25, centred on level 3), both labelled conditional: conditional on the order
persisting, the temporal and iterative errors having been measured on L1 only. For the other
monotone QoIs (orders 3-7.5, far from 2) the GCI is a provisional indicator and no Richardson
value is given, as for FSI3. The *_smoothed rows are a force-noise diagnostic, not table QoIs:
their GCIs are labelled provisional whatever their order (drag_amplitude_smoothed: 2.05).
r = (N3/N1)^(1/4) from the fluid cell counts; dt is reduced by sqrt(2) per level (scaled).
The *_smoothed rows use the 4 ms moving average of ht_coupled_analysis.py (force noise check).
"""
import csv
import math
import sys

CELLS = (96712, 191266, 381514)  # Gmsh v2 family
R = (CELLS[2] / CELLS[0]) ** 0.25
# Featflow FSI2 tables (FeatflowFSI; Turek et al. 2010), dt = 0.0005 s: level 4 (reference) and level 3
FF4 = {"ux_midrange": -14.85, "ux_amplitude": 12.70, "uy_midrange": 1.30, "uy_amplitude": 81.6,
       "frequency": 1.93, "drag_midrange": 215.06, "drag_amplitude": 77.65, "lift_amplitude": 237.8}
FF3 = {"ux_midrange": -14.48, "ux_amplitude": 12.45, "uy_midrange": 1.24, "uy_amplitude": 80.7,
       "frequency": 1.93, "drag_midrange": 213.05, "drag_amplitude": 75.74, "lift_amplitude": 234.8}
# summary values of Turek and Hron (2006), level 4 at dt = 0.001 s (for information)
TH06 = {"ux_midrange": -14.58, "ux_amplitude": 12.44, "uy_midrange": 1.23, "uy_amplitude": 80.6,
        "frequency": 2.0, "drag_midrange": 208.83, "drag_amplitude": 73.75, "lift_amplitude": 234.2}
CONDITIONAL = ("ux_midrange", "drag_amplitude")
QOI = (("ux_midrange", 1e3, "mm"), ("ux_amplitude", 1e3, "mm"), ("uy_midrange", 1e3, "mm"),
       ("uy_amplitude", 1e3, "mm"), ("frequency", 1.0, "Hz"), ("drag_midrange", 1.0, "N/m"),
       ("drag_amplitude", 1.0, "N/m"), ("lift_amplitude", 1.0, "N/m"),
       ("drag_amplitude_smoothed", 1.0, "N/m"), ("lift_amplitude_smoothed", 1.0, "N/m"))


def pct(a, b):
    return f"{100 * (a - b) / abs(b):+.2f}"


def main() -> int:
    rows = list(csv.DictReader(open(sys.argv[1])))
    w = csv.writer(sys.stdout)
    w.writerow(["qoi", "unit", "L1", "L2", "L3", "change_L1_L2_pct", "change_L2_L3_pct",
                "r_eff", "observed_order", "richardson_value", "richardson_vs_L3_pct", "gci_pct", "label",
                "Featflow_L4", "L3_vs_Featflow_L4_pct", "Featflow_L3_to_L4_pct",
                "L1_vs_Featflow_L4_pct", "TurekHron2006_summary"])
    for key, scale, unit in QOI:
        f1, f2, f3 = (float(r[key]) * scale for r in rows)   # coarse to fine
        d12, d23 = f2 - f1, f3 - f2
        c12, c23 = 100 * d12 / abs(f1), 100 * d23 / abs(f2)
        if d12 * d23 > 0 and abs(d23) < abs(d12):
            p = math.log(d12 / d23) / math.log(R)
            gci = 100 * 1.25 * abs(d23 / f3) / (R ** p - 1)
            ps, gs = f"{p:.2f}", f"{gci:.3f}"
            if key in CONDITIONAL:
                fre = f3 + d23 / (R ** p - 1)
                res, rel = f"{fre:.6g}", f"{100 * (fre - f3) / abs(f3):+.3f}"
                label = "order near 2: conditional Richardson value and GCI"
            else:
                res, rel = "", ""
                label = "monotone, decreasing change: provisional GCI"
        else:
            ps, gs, res, rel, label = "", "", "", "", "not monotone or change not decreasing: no order"
        base = key.replace("_smoothed", "")
        ff4 = FF4.get(base)
        w.writerow([key, unit, f"{f1:.6g}", f"{f2:.6g}", f"{f3:.6g}", f"{c12:+.3f}", f"{c23:+.3f}",
                    f"{R:.4f}", ps, res, rel, gs, label,
                    ff4 if ff4 is not None else "", pct(f3, ff4) if ff4 else "",
                    pct(ff4, FF3[base]) if ff4 else "", pct(f1, ff4) if ff4 else "",
                    TH06.get(base, "")])
    return 0


if __name__ == "__main__":
    sys.exit(main())
