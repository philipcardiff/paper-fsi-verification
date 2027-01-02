#!/usr/bin/env python3
"""Collapsible channel: solid contribution = largest difference of the wall-midpoint history from that of the finest cubic solid (640 x 8) at the same fluid mesh
and time step, over the peak of the reference (the driver's definition, 'solidDiff'). 
usage: FSI_ARCHIVE=<data archive> solid_contribution.py   (reads histories/ and ../F1*.dat, writes coll_solid.csv)"""
import csv, importlib.util, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; D = HERE.parent; A = Path(os.environ["FSI_ARCHIVE"])
s = importlib.util.spec_from_file_location("d", A/"cases/collapsible/_driver/verification/scripts/collapsible_channel_verification.py"); d = importlib.util.module_from_spec(s); s.loader.exec_module(d)
peak = max(abs(v) for _, v in d.read_reference(d.REFERENCE_CSV)["wallMid"])
def dat(p): return [(float(a[0]), float(a[2])) for a in (l.split() for l in open(p)) if len(a) >= 3 and a[0][0].isdigit()]
def hist(name): p = HERE/f"histories/{name}.dat"; return dat(p) if p.exists() else None
rows = []
for N, L1 in ((160, "F1.dat"), (40, "F1_dt40.dat")):
    H = {(n, k): hist(f"S{n}_{k}_dt{N}") for n in (80, 160, 320, 640) for k in ("highOrder", "linear")}
    H[160, "highOrder"] = dat(D/L1)
    ref = dict(H[640, "highOrder"]); rt = {round(t, 9): v for t, v in ref.items()}
    oo = d.read_reference(d.REFERENCE_CSV.parent/f"collapsibleChannel_oomph_dt{N}.csv")["wallMid"]
    for (n, k), h in H.items():
        if not h: continue
        h = [(t, v) for t, v in h if t > 0]; assert all(round(t, 9) in rt for t, _ in h), (n, k)
        diff = [abs(v-rt[round(t, 9)]) for t, v in h]; i = max(range(len(h)), key=lambda j: diff[j]); tt, tv = d.trough(h, (0.3, 0.75))
        rows.append(dict(dt=f"1/{N}", solid=f"{n}x8", reconstruction=k, steps=len(h), solidDiff_pct=100*diff[i]/peak, at_t=h[i][0], trough_m=tv, trough_t=tt, vs_oomph_same_dt_pct=100*max(abs(v-d.interpolate(oo, t)) for t, v in h)/peak))
print("peak", peak)
with open(HERE/"coll_solid.csv", "w", newline="") as f: w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n"); w.writeheader(); w.writerows(rows)
for r in rows: print({k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()})
