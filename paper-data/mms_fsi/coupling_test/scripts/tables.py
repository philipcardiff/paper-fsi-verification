#!/usr/bin/env python3
"""tables.py: report tables from results/{runs,steps,fdiff}.csv"""
import csv, os, statistics as st
R = os.path.dirname(os.path.abspath(__file__)) + "/../results/"
runs = {(r["coupling"], r["test"], r["tol"], r["dt"]): r for r in csv.DictReader(open(R + "runs.csv"))}
fd = {(r["run"], r["dt"]): r for r in csv.DictReader(open(R + "fdiff.csv")) if r["refkind"] == "own"}
S = {}
for s in csv.DictReader(open(R + "steps.csv")): S.setdefault((s["coupling"], s["test"], s["tol"], s["dt"]), []).append(s)
Q = ["U", "p", "D", "Us", "intTrac"]; L = {q: q + "_L2" for q in Q}
for dt in ("0.005", "0.000625"):
    for c in "AIR":
        print("\n## dt", dt, c, "| L2 error at t=0.4 / reference; time-RMS error over 0.2-0.4 / reference (minus 1, %); field difference / reference error")
        ref = runs[c, "all", "1e-8" if dt == "0.005" else "1e-6", dt]
        for t in ("1e-3", "1e-4", "1e-5", "1e-6"):
            for k in ("all", "min"):
                r = runs[c, k, t, dt]; f = fd.get(("%s-%s-%s" % (c, k, t), dt)); s = S[c, k, t, dt]
                nf = [float(x["r1"]) for x in s if x["floor"] == "0"]; T = float(t)
                print(t, k, r["state"], "it %s" % r["it_mean"], "tot %s" % r["it_total"], "above %.1f%% (floor %s)" % (100*sum(x > T for x in nf)/len(s), r["floor_steps"]), "r1 med %.1e max %.1e" % (st.median(nf), max(nf)),
                      "r2max %.1e" % max(float(x["r2"]) for x in s if x["floor"] == "0"), end=" | ")
                if not f: print("no value"); continue
                print("end%", " ".join("%+.3g" % (100*(float(r[L[q]])/float(ref[L[q]]) - 1)) for q in Q),
                      "| rms%", " ".join("%+.3g" % (100*float(f["dtRMS_" + q])) for q in Q),
                      "| fld%", " ".join("%.3g" % (100*float(f["diff_" + q])/float(ref[L[q]])) for q in Q))
