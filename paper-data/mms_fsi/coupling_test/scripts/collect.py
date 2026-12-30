#!/usr/bin/env python3
"""collect.py: one line per run of the coupling-test study -> results/runs.csv, plus the accepted residuals of
every step -> results/steps.csv. Errors are the volume-weighted L2 norms of the paper (postProcessing/mmsFsiErrors)."""
import csv, glob, os, re, statistics as st, sys
R = "RUNS_ROOT/mmscpl"
Q = ["U_L2", "p_L2", "D_L2", "Us_L2", "intTrac_L2"]
os.makedirs(R + "/results", exist_ok=True)
rows, steps = [], []
for d in sorted(glob.glob(R + "/runs/*/n64_dt*")):
    c, k, tol = re.match(r"([AIR])-(all|min)-(\S+)$", d.split("/")[-2]).groups()
    dt = d.split("_dt")[1]; T = float(re.sub("nofloor|floor.*", "", tol))
    state = "DONE" if os.path.exists(d + "/DONE") else "FAILED" if os.path.exists(d + "/FAILED") else "running"
    if not os.path.exists(d + "/log.solids4Foam"): continue
    r = dict(coupling=c, test=k, tol=tol, dt=dt, state=state)
    # The log repeats "Time = t, iteration: i" once per coupling iteration
    acc = {}; cur = None; fatal = 0; stall = 0; notconv = 0
    for L in open(d + "/log.solids4Foam", errors="replace"):
        if L.startswith("Time = "):
            m = re.match(r"Time = ([^\s,]+)(?:, iteration: (\d+))?", L)
            if cur is None or m.group(1) != cur["t"]:
                cur = acc[m.group(1)] = dict(t=m.group(1), it=0, r1=None, r2=None, floor=0, rp=None, rf=None)
        elif cur is None: continue
        elif "FSI relative residual1 norm" in L: cur["it"] += 1; cur["r1"] = float(L.split()[-1]); cur["floor"] = 0
        elif "FSI residual2 norm" in L: cur["r2"] = float(L.split()[-1])
        elif "accepted by outerCorrAbsolute" in L: cur["floor"] = 1
        elif "Robin pressure residual" in L: cur["rp"] = float(L.split()[-1])
        elif "Robin leakage-flux residual" in L: cur["rf"] = float(L.split()[-1])
        elif "stalled after" in L: stall += 1
        elif "PIMPLE: not converged" in L: notconv += 1
        elif re.search(r"FATAL|\bnan\b", L): fatal += 1
    A = [a for a in acc.values() if a["r1"] is not None]
    if not A: continue
    for a in A: steps.append([c, k, tol, dt] + [a[x] for x in ("t", "it", "r1", "r2", "floor", "rp", "rf")])
    r1 = [a["r1"] for a in A]
    r.update(steps=len(A), it_mean=round(st.mean(a["it"] for a in A), 2), it_max=max(a["it"] for a in A), it_total=sum(a["it"] for a in A),
             share_r1_above=round(sum(x > T for x in r1)/len(A), 4), share_r2_above=round(sum(a["r2"] > T for a in A)/len(A), 4),
             r1_above_not_floor=round(sum(a["r1"] > T and not a["floor"] for a in A)/len(A), 4),
             floor_steps=sum(a["floor"] for a in A), at_limit=sum(a["it"] >= 1000 for a in A), r1_median="%.3e" % st.median(r1), r1_max="%.3e" % max(r1),
             r2_median="%.3e" % st.median(a["r2"] for a in A), r2_max="%.3e" % max(a["r2"] for a in A),
             stalled=stall, fluid_notconv=notconv, fatal=fatal)
    if not os.path.exists(d + "/postProcessing/mmsFsiErrors/errors.dat"): print("no error data:", d); continue
    E = open(d + "/postProcessing/mmsFsiErrors/errors.dat").read().splitlines()
    nm = E[0].lstrip("#").split(); H = [dict(zip(nm, map(float, l.split()))) for l in E[1:]]
    r["t_end"] = H[-1]["time"]
    for q in Q: r[q] = "%.6e" % H[-1][q]
    r["wall_s"] = open(d + "/time.log").read().split()[1] if os.path.exists(d + "/time.log") else ""
    r["host"] = open(d + "/host.txt").read().split(".")[0]; r["job"] = open(d + "/jobid").read().strip().replace(" ", "_")
    rows.append(r)
with open(R + "/results/runs.csv", "w") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
with open(R + "/results/steps.csv", "w") as f:
    w = csv.writer(f); w.writerow("coupling test tol dt t it r1 r2 floor rp rf".split()); w.writerows(steps)
print("core-h %.2f, states %s" % (sum(float(r["wall_s"] or 0) for r in rows)/3600, {s: sum(r["state"] == s for r in rows) for s in {r["state"] for r in rows}}))
for r in rows: print(*[r[k] for k in "coupling test tol dt state it_mean it_max share_r1_above r1_above_not_floor floor_steps r1_median r1_max r2_max stalled fluid_notconv fatal U_L2 p_L2 D_L2 Us_L2 intTrac_L2 wall_s".split()])
