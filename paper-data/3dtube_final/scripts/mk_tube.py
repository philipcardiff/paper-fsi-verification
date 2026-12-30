#!/usr/bin/env python3
"""Recommended formulation applied to a copy of the 3dTube tutorial (StVK wall, Robin-Neumann).
usage: mk_tube.py <case root> <variant>
 V0   the paper's tolerances. VL fluid linear solvers, VO fluid outer loop, VC coupling, VS solid Newton: that group alone at the
 values of the driver's --tight-tolerances. VT: all of them."""
import re, sys
from pathlib import Path
root, var = Path(sys.argv[1]), sys.argv[2]
def sub(path, pat, rep, n=1):
    t = path.read_text(); t, c = re.subn(pat, rep, t, flags=re.M); assert c == n, (path, pat, c); path.write_text(t)
# St Venant-Kirchhoff wall (as in the paper)
sub(root/"constant/solid/mechanicalProperties", r"^(\s*)type(\s+)linearElastic;", r"\1type\2StVenantKirchhoffElastic;")
s = root/"constant/solid/solidProperties"
sub(s, r"^solidModel linearGeometryTotalDisplacement;", "solidModel nonLinearGeometryTotalLagrangianTotalDisplacement;")
sub(s, r'nonLinearGeometryUpdatedLagrangianCoeffs"\n\{', 'nonLinearGeometryUpdatedLagrangianCoeffs|nonLinearGeometryTotalLagrangianTotalDisplacementCoeffs"\n{\n    // Recommended formulation: deformed traction area from the surface gradient\n    tractionPatchSurfaceGradient yes;\n\n    // Write the fields a consistent restart needs\n    restart yes;\n')
# full interface pressure condition and all-measure test
sub(root/"0/fluid.robin/p", r"^(\s*)type(\s+)elasticWallPressure;", r"\1type\2elasticWallPressure;\n\1viscousTerm yes;")
sub(root/"constant/fsiProperties.robin", r"^(\s*)(outerCorrTolerance\s+1e-6;)", r"\1\2\n\1requireAllResidualMeasures yes;")
f, sol, fsi = root/"system/fluid/fvSolution", root/"system/solid/fvSolution", root/"constant/fsiProperties.robin"
g = {"V0": "", "VT": "LOCS"}.get(var, var[1:])
if "L" in g:
    sub(f, r"(relTol\s+)(1e-03|0\.001)\s*;", r"\g<1>1e-06;", 3); sub(f, r"(tolerance\s+)1e-06\s*;", r"\g<1>1e-09;")
if "O" in g: sub(f, r"((?:relTol|tolerance)\s+)1e-5\s*;", r"\g<1>1e-7;", 2)
if "S" in g: sub(sol, r'snes_rtol\s+"1e-6"\s*;', 'snes_rtol "1e-9";\n            ksp_rtol "1e-8";')
if "C" in g: sub(fsi, r"(outerCorrTolerance\s+)1e-6\s*;", r"\g<1>1e-8;")
print("made", root, var, g)
