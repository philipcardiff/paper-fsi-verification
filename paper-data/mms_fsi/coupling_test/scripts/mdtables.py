#!/usr/bin/env python3
"""mdtables.py <dt>: markdown tables of the report from results/*.csv"""
import csv, os, sys, statistics as st
R = os.path.dirname(os.path.abspath(__file__)) + "/../results/"; dt = sys.argv[1]
runs = {(r["coupling"], r["test"], r["tol"]): r for r in csv.DictReader(open(R + "runs.csv")) if r["dt"] == dt}
fd = {r["run"]: r for r in csv.DictReader(open(R + "fdiff.csv")) if r["refkind"] == "own" and r["dt"] == dt}
S = {}
for s in csv.DictReader(open(R + "steps.csv")):
    if s["dt"] == dt: S.setdefault((s["coupling"], s["test"], s["tol"]), []).append(s)
Q = ["U", "p", "D", "Us", "intTrac"]; NM = dict(A="Aitken", I="IQN-ILS", R="Robin-Neumann")
rt = "1e-8" if dt == "0.005" else "1e-6"
g = lambda x: "%.0f" % x if x >= 100 else "%.1f" % x if x >= 10 else "%.2g" % x
f3 = lambda x: "x%.3g" % x if x >= 2 else "%+.1f%%" % (100*(x - 1)) if abs(x - 1) >= 5e-4 else "0.0%"
print("| Coupling, tolerance, test | v_F | p_F | D_S | solid velocity | traction | iterations/step | r1 > tol (%) | accepted r1, median / largest |")
print("|---|---|---|---|---|---|---:|---:|---|")
for c in "AIR":
    for t in ("1e-3", "1e-4", "1e-5", "1e-6"):
        for k in ("all", "min"):
            r = runs[c, k, t]; s = S[c, k, t]; ref = runs[c, "all", rt]; ok = r["state"] == "DONE"
            nf = [float(x["r1"]) for x in s if x["floor"] == "0"]
            e = " | ".join("%.3e (%s)" % (float(r[q + "_L2"]), f3(float(r[q + "_L2"])/float(ref[q + "_L2"]))) for q in Q) if ok else "stopped at t = %s | | | |" % s[-1]["t"]
            print("| %s, %s, %s | %s | %s | %.1f | %.1e / %.1e |" % (NM[c], t, "either" if k == "min" else "all", e, r["it_mean"], 100*sum(x > float(t) for x in nf)/len(s), st.median(nf), max(nf)))
print("\nIterative error (field difference from the reference at t = 0.4) in % of the total L2 error: v_F / p_F / D_S / solid velocity / traction; in brackets the time-RMS traction error over 0.2-0.4 relative to the reference\n")
print("| Tolerance | " + " | ".join("%s, %s" % (NM[c], k) for c in "AI" for k in ("all", "either")) + " |\n|---|---|---|---|---|")
for t in ("1e-3", "1e-4", "1e-5", "1e-6"):
    o = []
    for c in "AI":
        for k in ("all", "min"):
            f = fd.get("%s-%s-%s" % (c, k, t)); ref = runs[c, "all", rt]
            if f and k == "all" and t == rt: o.append("reference"); continue
            o.append(" / ".join(g(100*float(f["diff_" + q])/float(ref[q + "_L2"])) for q in Q) + " (%s)" % f3(1 + float(f["dtRMS_intTrac"])) if f else "stopped")
    print("| %s | %s |" % (t, " | ".join(o)))
