#!/usr/bin/env python3
"""Axisymmetric wedge with the recommended formulation, generated with the paper's make_case.py from the 3dTube tutorial of 5456df797.
usage: mk_axi.py <name> --mesh L --dt s [--cores n] [--end s] [--law stvk|hooke] [--inlet ramp|instant|smooth] [--scheme backward|Euler] [--E Pa]
On top of make_case.py (its geometry, monitors, direct mapping, assembled solid Jacobian): elasticWallPressure with the viscous term,
all-measure test, surface-gradient traction area, inverseFaceDistance, and residual control of the fluid outer loop on p (1e-8, at most 50
correctors). U is left out: its component normal to the one-cell wedge is round-off, whose normalised residual stays near 6e-5."""
import argparse, json, math, os, re, shutil, subprocess, sys
from pathlib import Path
S = Path(__file__).resolve().parent; A = S.parents[1]/"3dtube_axisymmetric/scripts"; R = Path(os.environ["RUN_DIR"])   # where the cases are written
T = Path(os.environ["TUTORIAL"])   # tutorials/fluidSolidInteraction/3dTube of the solids4foam source tree
a = argparse.ArgumentParser(); a.add_argument("name"); a.add_argument("--mesh", type=int, required=True); a.add_argument("--dt", type=float, required=True)
a.add_argument("--cores", type=int, default=1); a.add_argument("--end", type=float, default=0.02); a.add_argument("--law", default="stvk")
a.add_argument("--inlet", default="ramp"); a.add_argument("--scheme", default="backward"); a.add_argument("--E", type=float, default=3e5)
a.add_argument("--ptol", default="1e-8"); a = a.parse_args()
def sub(path, pat, rep, n=1):
    t = path.read_text(); t, c = re.subn(pat, rep, t, flags=re.M | re.S); assert c == n, (path, pat, c); path.write_text(t)
case = R/"axi"/a.name; assert not case.exists(), case; case.parent.mkdir(exist_ok=True)
tpl = R/"tpl"/a.name; shutil.rmtree(tpl, ignore_errors=True); tpl.parent.mkdir(exist_ok=True)
shutil.copytree(T, tpl, symlinks=True, ignore=shutil.ignore_patterns("work", "postProcessing", "processor*", "log.*", "__pycache__"))
subprocess.run([sys.executable, S/"mk_tube.py", tpl, "V0"], check=True); subprocess.run([sys.executable, S/"motiontol.py", tpl], check=True); subprocess.run(["bash", S/"fd.sh", tpl], check=True)
if a.law == "hooke":
    sub(tpl/"constant/solid/mechanicalProperties", r"^([ \t]*)type(\s+)StVenantKirchhoffElastic;", r"\1type\2linearElastic;")
    sub(tpl/"constant/solid/solidProperties", r"^solidModel nonLinearGeometryTotalLagrangianTotalDisplacement;", "solidModel linearGeometryTotalDisplacement;")
if a.E != 3e5: sub(tpl/"constant/solid/mechanicalProperties", r"(\]\s+)3e5;", r"\g<1>%g;" % a.E)
subprocess.run([sys.executable, A/"make_case.py", "--template", tpl, "--level", str(a.mesh), "--out", case, "--cores", str(a.cores),
                "--end-time", repr(a.end), "--base-dt", repr(a.dt*2**(a.mesh-1))], check=True)
shutil.rmtree(tpl)
sub(case/"0/fluid.robin/p", r"^([ \t]*)type(\s+)elasticWallPressure;", r"\1type\2elasticWallPressure;\n\1viscousTerm yes;")
f = case/"system/fluid/fvSolution"
sub(f, r"^([ \t]*)nOuterCorrectors\s+20;", r"\1nOuterCorrectors            50;")
sub(f, r"residualControl\s*\{\s*U\s*\{[^}]*\}\s*\}",
    "residualControl\n    {\n        p\n        {\n            relTol    0;\n            tolerance %s;\n        }\n    }" % a.ptol)
c = case/"system/controlDict"
sub(c, r"^writePrecision\s+\d+;", "writePrecision  12;")
# second probe set, half an L4 cell further on, as in the 3-D runs
loc = " ".join("(%.10g %.10g 0)" % (0.005*k+3.90625e-5, 0.0005*2**.5) for k in range(1, 10))
sub(c, r"^functions\s*\{", "functions\n{\n    shiftedAxisPressure\n    {\n        type            probes;\n        libs            (\"libsampling.so\");\n"
    "        region          fluid;\n        writeControl    timeStep;\n        writeInterval   1;\n        fields          (p);\n"
    "        probeLocations  (" + loc + ");\n    }\n")
if a.scheme != "backward":
    sub(case/"system/fluid/fvSchemes", r"(ddtSchemes\s*\{\s*default\s+)\w+;", r"\g<1>%s;" % a.scheme)
    sub(case/"system/solid/fvSchemes", r"(d2dt2Schemes\s*\{\s*default\s+)\w+;", r"\g<1>%s;" % a.scheme)
    sub(case/"system/solid/fvSchemes", r"(^ddtSchemes\s*\{\s*default\s+)\w+;", r"\g<1>%s;" % a.scheme)
P = 1.3332; ts = case/"0/fluid.robin/time-series"
def table(q): ts.write_text("(\n" + "".join("    (%.10g %.10g)\n" % x for x in q) + ")\n")
if a.inlet == "instant": table([(0, P), (3e-3, P), (3.0000001e-3, 0), (1e-2, 0)])
elif a.inlet == "smooth":   # half-cosine rise over 0.6 ms (three periods of the oscillation); switch-off as in the paper
    Tr = 6e-4; n = 600
    table([(k*Tr/n, P*0.5*(1-math.cos(math.pi*k/n))) for k in range(n+1)] + [(3e-3, P), (3.1e-3, 0), (1e-2, 0)])
elif a.inlet == "smooth2":   # half-cosine rise and half-cosine fall, both over 0.6 ms
    Tr = 6e-4; n = 600; q = [(k*Tr/n, P*0.5*(1-math.cos(math.pi*k/n))) for k in range(n+1)]
    table(q + [(3e-3+t, P-p) for t, p in q] + [(1e-2, 0)])
else: assert a.inlet == "ramp"
m = json.loads((case/"axi_settings.json").read_text())
m.update(law=a.law, inlet=a.inlet, time_scheme=a.scheme, E=a.E, p_residual_control=a.ptol, formulation="recommended")
(case/"axi_settings.json").write_text(json.dumps(m, indent=2)+"\n"); print("made", case)
