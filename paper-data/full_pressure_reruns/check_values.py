#!/usr/bin/env python3
"""Recompute the values that the paper quotes from the reruns archived here.

Usage: python3 check_values.py      (standard library only; run from anywhere)
Prints computed value, paper value and ok/DIFFERS at the printed precision.
"""
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent
differs = 0


def table(path):
    with open(path) as fh:
        return list(csv.DictReader(fh))


def show(label, value, paper):
    """paper: the printed number as a string; compared at its last digit."""
    global differs
    mantissa, _, exponent = paper.partition("e")
    digits = len(mantissa.partition(".")[2])
    unit = 10.0 ** ((int(exponent) if exponent else 0) - digits)
    ok = abs(value - float(paper)) <= 0.5 * unit * (1 + 1e-6)
    differs += not ok
    print(f"  {label:46s} {value:14.7g}  paper {paper:>10s}  {'ok' if ok else 'DIFFERS'}")


def order(a, b, c):
    return math.log2((b - a) / (c - b))


print("Ring added-mass problem (tab:provenance)")
new = {r["name"]: r for r in table(HERE / "ring/ringAddedMass_results.csv")}
old = {r["name"]: r for r in table(DATA / "ring_added_mass_mwp/ringAddedMass_results.csv")}
common = [n for n in new if n in old]
show("largest relative change of omega", max(abs(float(new[n]["omega"]) / float(old[n]["omega"]) - 1) for n in common), "2.4e-7")
show("largest change of ratio error (points)", 100 * max(
    abs(float(new[n]["ratio_error"]) - float(old[n]["ratio_error"])) for n in common if new[n]["ratio_error"]), "2.4e-5")

print("Womersley tube, L3, 200 steps per period (tab:womersley)")
finest = next(r for r in table(HERE / "womersley/womersleyTube_results.csv") if r["name"] == "robin_m4_n200")
for key, paper in (("profile", "1.20e-3"), ("flow_amp", "-3.17e-4"), ("flow_phase", "7.6e-5"), ("wallMid_amp", "-2.46e-4"),
                   ("wallMid_phase", "-1.21e-3"), ("speed", "1.6e-6"), ("attenuation", "-2.00e-3")):
    show(key, float(finest[key]), paper)

print("Collapsible channel, L1-L4 (Section sec:collapsible)")


def midpoint(path):
    with open(path) as fh:
        return [float(line.split()[2]) for line in fh if line[0].isdigit()]


changes = []
for n in (1, 2, 3, 4):
    a, b = midpoint(HERE / f"collapsible/F{n}.dat"), midpoint(DATA / f"collapsible_mesh_study/F{n}.dat")
    changes.append(100 * max(abs(x - y) for x, y in zip(a, b)) / 0.216)
show("full against acc. condition (% of peak)", max(changes), "0.007")

print("Manufactured solution, Robin-Neumann, n = 128, dt = 0.0025 (tab:refvals_mms)")
errors = [r for r in table(HERE / "mms_robin_neumann/errors.csv") if r["n"] == "128" and abs(float(r["time"]) - 0.4) < 1e-9
          and abs(float(r["dt"]) - 0.0025) < 1e-12]
norm = {r["series"]: r for r in errors}
rn = norm["c-R-sin4"]
for key, paper in (("U_L2", "5.53e-4"), ("p_L2", "1.12e-3"), ("D_L2", "3.41e-5"), ("Us_L2", "2.05e-4"),
                   ("intD_L2", "6.53e-5"), ("intTrac_L2", "1.10e-3")):
    show(key, float(rn[key]), paper)
keys = ("U_L2", "p_L2", "D_L2", "Us_L2", "intD_L2", "intTrac_L2")
fields = ("U", "p", "D", "Us", "intTrac")
space = {(r["quantity"], r["n"]): float(r["L2_extrap"]) for r in table(HERE / "mms_robin_neumann/sextrap.csv")}
time = table(HERE / "mms_robin_neumann/tdiff.csv")
for q, spatial, temporal in zip(fields, ("1.65 1.74 1.92", "1.93 1.81 1.90", "2.33 2.34 2.25", "2.77 2.29 2.09", "2.16 2.20 1.99"),
                                ("1.82 1.84 1.69", "1.76 1.81 1.70", "1.90 1.96 1.98", "1.88 1.99 2.00", "2.07 1.98 1.95")):
    for a, b, paper in zip(("16", "32", "64"), ("32", "64", "128"), spatial.split()):
        show(f"{q}: space order, n = {a} to {b}", math.log2(space[q, a] / space[q, b]), paper)
    d = [float(r["diff_L2"]) for r in time if r["quantity"] == q]
    for i, paper in enumerate(temporal.split()):
        show(f"{q}: time order, pair {i + 1}", math.log2(d[i] / d[i + 1]), paper)
show("tolerance 1e-7 against 1e-6 (%)", 100 * max(abs(float(norm["c-R-sin4-all7"][k]) / float(rn[k]) - 1) for k in keys), "0.36")
show("either- against all-measure test (%)", 100 * max(abs(float(norm["c-R-sin4-leg6"][k]) / float(rn[k]) - 1) for k in keys), "0")

print(f"{differs} value(s) differ from the paper")
