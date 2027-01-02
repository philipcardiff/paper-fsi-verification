#!/usr/bin/env python3
"""3-D tube: BDF1 against BDF2.
Each case is a reported run of the data archive with only the entries below changed.
usage: FSI_ARCHIVE=<data archive> setup_cases.py <output directory>"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path
A = Path(os.environ["FSI_ARCHIVE"]); OUT = Path(sys.argv[1]); OUT.mkdir(parents=True)
def sub(p, pat, rep, n=1):
    t, k = re.subn(pat, rep, p.read_text(), flags=re.M | re.S); assert k == n, (p, pat, k); p.write_text(t)
def new(name, src):
    d = OUT/name; d.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, A/"tools/rebuild_case.py", A/"cases"/src, d], check=True, stdout=subprocess.DEVNULL); return d
# 3. tube: time scheme and time step
def tube(name, src, scheme, dt, old):
    d = new(name, src); c = d/"system/controlDict"; sub(c, r"^(deltaT\s+)[^;]+;", rf"\g<1>{dt};")
    if scheme != "backward":
        sub(d/"system/fluid/fvSchemes", r"(^ddtSchemes\s*\{\s*default\s+)backward;", r"\1Euler;")
        for s in ("d2dt2Schemes", "ddtSchemes"): sub(d/"system/solid/fvSchemes", rf"(^{s}\s*\{{\s*default\s+)backward;", r"\1Euler;")
    for j in ("axi_settings.json", "verification_settings.json"):
        if (d/j).exists(): m = json.loads((d/j).read_text()); m["delta_t_s"] = float(dt) if j[0] == "a" else dt; m["time_scheme"] = scheme; (d/j).write_text(json.dumps(m, indent=2)+"\n")
T = {"1e-4": "1e4", "5e-5": "5e5", "2.5e-5": "25e5", "1.25e-5": "125e5"}
for dt in ("1e-4", "5e-5", "2.5e-5", "1.25e-5"): tube(f"tube/L1_bdf1_{dt}", "tube3d/L1", "Euler", dt, 0)
for dt in ("1e-4", "5e-5"): tube(f"tube/L1_bdf2_{dt}", "tube3d/L1", "backward", dt, 0)
for s, b in (("Euler", "bdf1"), ("backward", "bdf2")): tube(f"tube/L2_{b}_1e-4", "tube3d/L2", s, "1e-4", 0)
for w, src in (("W3", "W3"), ("W4", "W4")):
    for s, b in (("Euler", "bdf1"), ("backward", "bdf2")): tube(f"axi/{w}_{b}_1e-4", f"tube_axisymmetric/{src}", s, "1e-4", 0)
for dt in ("5e-5", "2.5e-5", "1.25e-5"): tube(f"axi/W3_bdf1_{dt}", "tube_axisymmetric/W3", "Euler", dt, 0)
# 3b. tube, L1, Hookean wall with the reported formulation (for the comparison with Kratos); the two entries are those of tube_axisymmetric/W4hooke
def hooke(name, src):
    d = OUT/name; shutil.copytree(OUT/src, d, symlinks=True) if (OUT/src).exists() else new(name, src)
    sub(d/"constant/solid/mechanicalProperties", r"^([ \t]*)type(\s+)StVenantKirchhoffElastic;", r"\1type\2linearElastic;")
    sub(d/"constant/solid/solidProperties", r"^solidModel nonLinearGeometryTotalLagrangianTotalDisplacement;", "solidModel linearGeometryTotalDisplacement;")
hooke("tube/L1_hooke_bdf1_1e-4", "tube/L1_bdf1_1e-4"); hooke("tube/L1_hooke_bdf2_2.5e-5", "tube3d/L1")
