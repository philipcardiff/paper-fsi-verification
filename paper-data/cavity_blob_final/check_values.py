#!/usr/bin/env python3
"""Recompute the values that the paper quotes for the flexible-bottom cavity and the blob in treacle.

Usage: python3 check_values.py      (standard library only; run from anywhere)
Prints computed value, paper value and ok/DIFFERS at the printed precision.
"""
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
differs = 0


def table(path):
    with open(HERE / path) as fh:
        return list(csv.DictReader(fh))


def show(label, value, paper):
    """paper: the printed number as a string; compared at its last digit."""
    global differs
    mantissa, _, exponent = paper.partition("e")
    unit = 10.0 ** ((int(exponent) if exponent else 0) - len(mantissa.partition(".")[2]))
    ok = abs(value - float(paper)) <= 0.5 * unit * (1 + 1e-6)
    differs += not ok
    print(f"  {label:60s} {value:14.7g}  paper {paper:>10s}  {'ok' if ok else 'DIFFERS'}")


def bound(label, value, paper):
    """The paper quotes an upper bound."""
    global differs
    ok = value <= float(paper)
    differs += not ok
    print(f"  {label:60s} {value:14.3g}  paper <= {paper:>7s}  {'ok' if ok else 'DIFFERS'}")


def order(a, b, c):
    return math.log2((b - a) / (c - b))


def limit(f):
    return f[3] + (f[3] - f[2]) / (2 ** order(*f[1:]) - 1)


def extrapolate(f, name, orders, lim, gci):
    show(f"{name}: order L1-L3", order(*f[:3]), orders[0])
    show(f"{name}: order L2-L4", order(*f[1:]), orders[1])
    show(f"{name}: Richardson limit", limit(f), lim)
    show(f"{name}: GCI (%)", 125 * abs(limit(f) / f[3] - 1), gci)
    return limit(f)


def cavity(path, level):
    row = next(r for r in table(f"cavity/{path}.csv") if int(r["level"]) == level)
    return float(row["uy_m"]), float(row["fy_n"])


print("Flexible-bottom cavity")
c = [cavity(f"L{n}", n) for n in (1, 2, 3, 4)]
show("u_y on L4 (m)", c[3][0], "-0.239851")
show("F_y on L4 (N/m)", c[3][1], "-5.256151")
uy = extrapolate([v[0] for v in c], "u_y", ("1.89", "1.94"), "-0.240519", "0.35")
fy = extrapolate([v[1] for v in c], "F_y", ("1.96", "1.96"), "-5.257812", "0.040")
for name, ref, p in (("SU2-CalculiX", (-0.2405588, -5.257784), ("0.017", "0.0005")),
                     ("FEniCSx", (-0.2405442, -5.2578015), ("0.011", "0.0002"))):
    show(f"u_y limit against {name} (%)", 100 * abs(uy / ref[0] - 1), p[0])
    show(f"F_y limit against {name} (%)", 100 * abs(fy / ref[1] - 1), p[1])
show("u_y of Tukovic et al. (2018) above our limit (%)", 100 * (-0.25103 / uy - 1), "4.4")
show("u_y of ANSYS above our limit (%)", 100 * (-0.25364 / uy - 1), "5.5")
d = [cavity("dt0.0625", n) for n in (1, 2, 3)]
for n, p in enumerate(("0.21", "0.014", "0.005")):
    show(f"F_y on L{n + 1}, dt reduced to 0.0625 s (%)", 100 * abs(d[n][1] / c[n][1] - 1), p)
d.append(c[3])
show("largest change of the limits, dt = 0.0625 s on all levels (%)",
     100 * max(abs(limit([v[0] for v in d]) / uy - 1), abs(limit([v[1] for v in d]) / fy - 1)), "0.003")
t = [cavity(f"tight_L{n}", n) for n in (1, 2, 3)]
bound("tight tolerances, L1-L3, u_y and F_y (relative)",
      max(abs(t[n][i] / c[n][i] - 1) for n in range(3) for i in (0, 1)), "5e-6")
h = [r for r in table("cavity/L4_history.csv") if r["uy_tight_m"]]
print(f"  tight tolerances on L4, 12 s < t <= {h[-1]['t_s']} s, largest difference in F_y (not quoted): "
      f"{max(abs(float(r['Fy_tight_N']) / float(r['Fy_N']) - 1) for r in h if float(r['t_s']) > 12):.1e}")

print("Blob in treacle")
m = table("blob/mesh.csv")
q = {k: [float(r[k]) for r in m] for k in ("dx_t1_m", "dx_steady_m", "dy_steady_m")}
show("steady u_x on L4 (m)", q["dx_steady_m"][3], "0.1392920")
show("u_x at 1 s on L4 (m)", q["dx_t1_m"][3], "0.0608324")
show("steady u_y on L4 (m)", q["dy_steady_m"][3], "-0.0138654")
ux = extrapolate(q["dx_steady_m"], "steady u_x", ("1.26", "1.67"), "0.140003", "0.64")
u1 = extrapolate(q["dx_t1_m"], "u_x at 1 s", ("1.39", "1.80"), "0.0610013", "0.35")
show("steady u_x, L4 below the limit (%)", 100 * (1 - q["dx_steady_m"][3] / ux), "0.51")
show("u_x at 1 s, L4 below the limit (%)", 100 * (1 - q["dx_t1_m"][3] / u1), "0.28")
u = q["dy_steady_m"]
show("steady u_y: order L1-L3", order(*u[:3]), "1.28")
show("steady u_y: order L2-L4", order(*u[1:]), "1.09")
show("steady u_y: last change (%)", 100 * (u[3] / u[2] - 1), "1.4")
for name, value, ours, p in (("Kratos L5, steady u_x", 0.1400699, ux, "0.05"),
                             ("Kratos L5, u_x at 1 s", 0.0610324, u1, "0.05"),
                             ("Kratos limit, steady u_x", 0.1404819, ux, "0.34"),
                             ("Kratos limit, u_x at 1 s", 0.0610772, u1, "0.12"),
                             ("FEniCSx limit, steady u_x", 0.1403023, ux, "0.21")):
    show(f"{name}, above ours (%)", 100 * (value / ours - 1), p)
show("Kratos L4, steady u_y, below ours in magnitude (%)", 100 * (1 - 0.0135717 / abs(u[3])), "2.1")
x = [float(r["dx_t1_m"]) for r in table("blob/time.csv")]
show("time order of u_x on L2, first three steps", order(*x[:3]), "2.11")
small = [abs(b - a) for a, b in zip(x[2:], x[3:])]
show("largest change at the smaller steps (m)", max(small), "1.2e-5")
show("smallest change at the smaller steps (m)", min(small), "0.6e-5")
last = table("blob/L4_coupling_tolerance.csv")
one, end = next(r for r in last if r["t_s"] == "1"), last[-1]
bound("tolerance 1e-6 against 1e-8 on L4 (relative)", max(
    abs(float(r[f"{k}_1e-6"]) / float(r[f"{k}_1e-8"]) - 1) for r, k in ((one, "ux"), (end, "ux"), (end, "uy"))), "2e-7")
bound("looser coupling or 100 outer correctors on L2 (m)", max(
    abs(float(r["ux_m"]) - {"0.015625": x[4], "0.0078125": x[5]}[r["delta_t_s"]])
    for r in table("blob/L2_checks.csv") if r["t_s"] == "1"), "2e-8")
s = [r for r in last if r["uy_inverseDistance_1e-6"] and 2 <= float(r["t_s"]) <= 2.6]
show("singular diffusivity, 1e-6 against 1e-8, u_y, t = 2-2.6 s (%)", max(100 * abs(
    float(r["uy_inverseDistance_1e-6"]) / float(r["uy_inverseDistance_1e-8"]) - 1) for r in s), "0.19")
show("steady u_y on L4, singular against regular diffusivity (%)",
     100 * abs(float(end["uy_1e-8"]) / float(end["uy_inverseDistance_1e-8"]) - 1), "0.17")
z, f = table("zero_gradient/blob_mesh.csv"), table("inverse_distance/blob/mesh.csv")
e = {k: [100 * abs(float(b[k]) / float(a[k]) - 1) for a, b in zip(z, f)] for k in q}
show("zero gradient to full condition, L1 and L2, smallest (%)", min(v for k in q for v in e[k][:2]), "0.9")
show("zero gradient to full condition, L1 and L2, largest (%)", max(v for k in q for v in e[k][:2]), "1.7")
show("zero gradient to full condition, L4, largest (%)", max(e[k][3] for k in q), "0.2")
show("zero gradient to full condition, u_x limits, largest (%)", max(100 * abs(
    limit([float(r[k]) for r in f]) / limit([float(r[k]) for r in z]) - 1) for k in ("dx_t1_m", "dx_steady_m")), "0.02")
print(f"{differs} value(s) differ from the paper")
