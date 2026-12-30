#!/usr/bin/env python3
"""fdiff.py: field difference at t = 0.4 of every finished run from the tight reference of the same coupling and
time step, using the loader of the paper's tdiff.py (difference of the pointwise errors, RMS over the cells).
Also the largest change over time of the L2 error norms, and their time RMS over 0.2 < t <= 0.4. -> results/fdiff.csv"""
import csv, glob, os, re, sys
import numpy as np
R = "RUNS_ROOT/mmscpl"; P = "RUNS_ROOT/mmsstd/pkg/mms_fsi"
os.environ["MMS_ENV"] = "RUNS_ROOT/mmsstd/env.sh"; os.environ["MMS_CASE"] = P + "/case"
src = open(P + "/study_2026-12/scripts/tdiff.py").read().split("\ndata = [load(r)")[0]
sys.argv = ["tdiff.py", "-", "-", "-", "--exact", "evalExactSin4"]; __file__ = P + "/study_2026-12/scripts/tdiff.py"
exec(src)
rms = lambda d: float(np.sqrt(np.mean(d**2 if d.ndim == 1 else np.sum(d**2, axis=1))))
N = {"U": "U_L2", "p": "p_L2", "D": "D_L2", "Us": "Us_L2", "intTrac": "intTrac_L2"}
def hist(d):
    L = open(d + "/postProcessing/mmsFsiErrors/errors.dat").read().splitlines(); nm = L[0].lstrip("#").split()
    A = np.array([[float(x) for x in l.split()] for l in L[1:]]); return dict({k: A[:, nm.index(v)] for k, v in N.items()}, t=A[:, nm.index("time")])
refs = {c: {"0.005": c + "-all-1e-8", "0.000625": c + "-all-1e-6"} for c in "AIR"}
cache = {}
def get(d):
    if d not in cache: cache[d] = (load(d), hist(d))
    return cache[d]
out = []
for d in sorted(glob.glob(R + "/runs/*/n64_dt*")):
    if not os.path.exists(d + "/DONE"): continue
    s = d.split("/")[-2]; dt = d.split("_dt")[1]
    for kind, ref in (("own", refs[s[0]][dt]), ("all1e-6", s[0] + "-all-1e-6")):
        rd = "%s/runs/%s/n64_dt%s" % (R, ref, dt)
        if not os.path.exists(rd + "/DONE"): print("no reference", s, dt, kind); continue
        (f, h), (g, k) = get(d), get(rd)
        r = dict(run=s, dt=dt, refkind=kind, ref=ref)
        for q in N:
            r["diff_" + q] = "%.4e" % rms(f[q] - g[q]); r["err_" + q] = "%.4e" % rms(g[q]) if q in ("U", "p") else ""
            r["dL2_" + q] = "%.4e" % ((h[q][-1] - k[q][-1])/k[q][-1])
            w = h["t"] > 0.2 + 1e-9; T = lambda x: float(np.sqrt(np.mean(x[w]**2)))
            r["tRMS_" + q] = "%.4e" % T(h[q]); r["dtRMS_" + q] = "%.4e" % (T(h[q])/T(k[q]) - 1)
            r["maxdL2_" + q] = "%.4e" % (np.max(np.abs(h[q] - k[q]))/np.max(k[q]))
        out.append(r)
with open(R + "/results/fdiff.csv", "w") as f:
    w = csv.DictWriter(f, out[0].keys()); w.writeheader(); w.writerows(out)
print(len(out), "comparisons")

# dt = 6.25e-4: error-norm histories against the runs with the floor of 1e-12, which stop at t = 0.398125; 0.2 < t <= 0.3975
for c in "AI":
    k = hist("%s/runs/%s-all-1e-8floor1e-12/n64_dt0.000625" % (R, c)); w = (k["t"] > 0.2 + 1e-9) & (k["t"] < 0.3975 + 1e-9)
    for s in ("all-1e-6", "all-1e-5", "all-1e-4", "min-1e-6"):
        h = hist("%s/runs/%s-%s/n64_dt0.000625" % (R, c, s)); m = min(len(w), len(h["t"])); v = w[:m]
        print("tight", c, s, w.sum(), *["%s rms %+.2e max %.2e" % (q, np.sqrt(np.mean(h[q][:m][v]**2)/np.mean(k[q][:m][v]**2)) - 1,
              np.max(np.abs(h[q][:m][v]/k[q][:m][v] - 1))) for q in N])
