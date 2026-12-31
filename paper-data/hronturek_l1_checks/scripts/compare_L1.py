#!/usr/bin/env python3
"""New L1 against the reported L1 (and FSI3 filter-only run), over the last window and all sliding five-period windows.
compare_L1.py <new.json> <reported g123.json>   (json of ht_coupled_analysis.py; L1, optionally L1f45, new)"""
import json, sys
new = {r["name"]: r for r in json.load(open(sys.argv[1]))}; rep = {r["name"]: r for r in json.load(open(sys.argv[2]))}
Q = ["ux_midrange", "ux_amplitude", "uy_midrange", "uy_amplitude", "frequency", "drag_midrange", "drag_amplitude", "lift_amplitude", "drag_plate_amplitude", "lift_plate_amplitude"]
p = lambda a, b: 100*(a/b-1)
print("windows", {k: r["window"] for k, r in new.items()})
print("qoi,reported_L1,new_L1,new-reported_%,range_over_windows_%,spread_reported_%,spread_new_%,L1-L2_%,L2-L3_%,|change|/|L2-L3|,|change|/spread,filter_only_%,rest_%")
for q in Q:
    a, b = new["L1"], new["new"]; ch = p(b[q], a[q])
    sl = [p(y[q], x[q]) for x, y in zip(a["sliding"][::-1], b["sliding"][::-1])]
    s = lambda r: 100*abs(r[q+"_spread"]/r[q]) if q+"_spread" in r else float("nan")
    l12, l23 = p(rep["L2"][q], rep["L1"][q]), p(rep["L3"][q], rep["L2"][q])
    f = p(new["L1f45"][q], a[q]) if "L1f45" in new else float("nan")
    print(f"{q},{a[q]:.8g},{b[q]:.8g},{ch:+.4f},{min(sl):+.4f}..{max(sl):+.4f}({len(sl)}),{s(a):.4f},{s(b):.4f},{l12:+.3f},{l23:+.3f},{abs(ch/l23):.2f},{abs(ch)/max(s(a),1e-9):.2f},{f:+.4f},{ch-f:+.4f}")
