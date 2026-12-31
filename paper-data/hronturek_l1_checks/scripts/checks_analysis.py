#!/usr/bin/env python3
"""Tables of the L1 tolerance and time-step checks: change from its baseline, L2->L3 change, period spread, window dependence."""
import json, subprocess, sys
A="../hronturek_gmsh_v2_runs/analysis"; R="../hronturek_gmsh_v2_runs/results"
def run(cases,tend,drift,out,nout="100"):
    c=[sys.executable,"-B",A+"/ht_coupled_analysis.py"]
    for k,v in cases: c+=["--case",f"{k}={v}"]
    subprocess.run(c+["--t-end",tend,"--drift-from",drift,"--n-outer",nout,"--json",out+".json","--csv",out+".csv"],check=True,stdout=subprocess.DEVNULL)
    return {r["name"]:r for r in json.load(open(out+".json"))}
Q=["ux_midrange","ux_amplitude","uy_amplitude","frequency","drag_midrange","drag_amplitude","lift_amplitude","uy_midrange","lift_midrange","drag_plate_amplitude","lift_amplitude_smoothed"]
p=lambda a,b:100*(a/b-1)
def table(new,base,rep):
    print("qoi,base,new,change_%,range_over_windows,spread_base_%,L2-L3_%,ratio_L2-L3,ratio_spread")
    for q in Q:
        c=p(new[q],base[q]); d=p(rep["L3"][q],rep["L2"][q]); s=100*abs(base[q+"_spread"]/base[q]) if q+"_spread" in base else None
        w=[p(y[q],x[q]) for x,y in zip(base["sliding"][::-1],new["sliding"][::-1])]
        print(f"{q},{base[q]:.8g},{new[q]:.8g},{c:+.4f},{min(w):+.4f}..{max(w):+.4f}({len(w)}),{s if s is None else round(s,4)},{d:+.3f},{abs(c/d):.3f},{'' if s is None else round(abs(c)/s,2)}")
f2={r["name"]:r for r in json.load(open(A+"/fsi2_g123.json"))}; f3={r["name"]:r for r in json.load(open(A+"/fsi3_g123.json"))}
r=run([("rep",R+"/fsi2_L1_np24"),("tol","checks/fsi2_L1_tol1e-7"),("dt","checks/fsi2_L1_dthalf")],"16","12","fsi2_checks")
print("### FSI2 windows",{k:v["window"] for k,v in r.items()})
for k in("tol","dt"): print("## FSI2",k); table(r[k],r["rep"],f2)
r=run([("rep",R+"/fsi3_L1_np24"),("tol","checks/fsi3_L1_tol1e-7"),("ctl","checks/fsi3_L1_from4_same"),("half","checks/fsi3_L1_from4_half")],"6","4","fsi3_checks")
print("### FSI3 windows",{k:v["window"] for k,v in r.items()})
print("## FSI3 control against reported"); table(r["ctl"],r["rep"],f3)
print("## FSI3 half against control"); table(r["half"],r["ctl"],f3)
print("## FSI3 half against reported"); table(r["half"],r["rep"],f3)
