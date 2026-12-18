#!/usr/bin/env python3
"""FSI3 v2 L1-L3 against the paper's family and the references, with the resolution of each change.
compare_l123_fsi3.py fsi3_g123.csv fsi3_windows.json PAPER_g123.csv [windows.csv]
fsi3_windows.json: ht_coupled_analysis.py --t-end 6 --drift-from 3.5. 'late windows': the last four
five-period windows (ends 5.29-5.84 s); 'all': the eight windows ending 4.55-5.84 s."""
import csv, json, math, sys
v = {r["name"]: r for r in csv.DictReader(open(sys.argv[1]))}
W = {r["name"]: r["sliding"] for r in json.load(open(sys.argv[2]))}
old = list(csv.DictReader(open(sys.argv[3])))
R = (381514 / 96712) ** 0.25
FR = {"ux_midrange": -2.890, "ux_amplitude": 2.729, "uy_amplitude": 35.03, "drag_midrange": 460.5, "drag_amplitude": 27.91, "lift_amplitude": 156.6}
FF = {"ux_midrange": -2.88, "ux_amplitude": 2.72, "uy_amplitude": 34.99, "frequency": 5.46, "drag_midrange": 460.5, "drag_amplitude": 27.74, "lift_amplitude": 153.91}
Q = (("ux_midrange", 1e3), ("ux_amplitude", 1e3), ("uy_amplitude", 1e3), ("frequency", 1), ("drag_midrange", 1), ("drag_amplitude", 1), ("lift_amplitude", 1))
pct = lambda a, b: 100 * (a - b) / abs(b)
w = csv.writer(sys.stdout)
w.writerow(["qoi", "L1", "L2", "L3", "d12_pct", "d23_pct", "period_spread_max_pct", "d12_all_windows_min", "d12_all_windows_max", "d23_all_windows_min", "d23_all_windows_max",
            "L3_late_window_range_pct", "order", "order_all_windows_min", "order_all_windows_max", "gci_provisional_pct", "oldL3", "L3_vs_oldL3_pct",
            "L1_vs_FR", "L2_vs_FR", "L3_vs_FR", "oldL3_vs_FR", "L1_vs_FF", "L2_vs_FF", "L3_vs_FF", "oldL3_vs_FF"])
def order(a, b, c):
    d, e = b - a, c - b
    return math.log(d / e) / math.log(R) if d * e > 0 and abs(e) < abs(d) else None
for k, s in Q:
    f = [float(v[l][k]) * s for l in ("L1", "L2", "L3")]
    o3 = float(old[2][k]) * s
    sp = max(100 * float(v[l].get(k + "_spread") or 0) / abs(float(v[l][k])) for l in v)
    T = list(zip(*([x[k] * s for x in W[l]] for l in ("L1", "L2", "L3"))))
    d12, d23 = [pct(b, a) for a, b, c in T], [pct(c, b) for a, b, c in T]
    ps = [order(*t) for t in T]; pv = [p for p in ps if p is not None]
    late = [t[2] for t in T[-4:]]
    p = order(*f)
    g = 125 * abs((f[2] - f[1]) / f[2]) / (R ** p - 1) if p else None
    F = lambda x, n=3: "" if x is None else f"{x:+.{n}f}"
    w.writerow([k, *(f"{x:.6g}" for x in f), F(pct(f[1], f[0])), F(pct(f[2], f[1])), f"{sp:.4f}" if sp else "", F(min(d12)), F(max(d12)), F(min(d23)), F(max(d23)),
                f"{100*(max(late)-min(late))/abs(f[2]):.4f}", F(p, 2), F(min(pv), 2) if p else "", F(max(pv), 2) if p else "", F(g), f"{o3:.6g}", F(pct(f[2], o3)),
                *(F(pct(x, FR[k])) if k in FR else "" for x in f + [o3]), *(F(pct(x, FF[k])) if k in FF else "" for x in f + [o3])])
