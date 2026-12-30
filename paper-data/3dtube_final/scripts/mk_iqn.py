#!/usr/bin/env python3
"""Recommended formulation of the Dirichlet-Neumann (IQN-ILS) variant of a 3dTube copy already edited by mk_tube.py: full interface
pressure condition, all-measure test, iteration limit 100 as for Robin-Neumann (tutorial: 30)."""
import re, sys
from pathlib import Path
root = Path(sys.argv[1])
def sub(path, pat, rep, n=1):
    t = path.read_text(); t, c = re.subn(pat, rep, t, flags=re.M | re.S); assert c == n, (path, pat, c); path.write_text(t)
sub(root/"0/fluid.pimpleFluid/p", r"^([ \t]*)type(\s+)movingWallPressure;", r"\1type\2movingWallPressure;\n\1viscousTerm yes;")
f = root/"constant/fsiProperties.pimpleFluid"
sub(f, r"(^IQNILSCoeffs\s*\{.*?outerCorrTolerance\s+1e-6;)", r"\1\n    requireAllResidualMeasures yes;")
sub(f, r"(^IQNILSCoeffs\s*\{.*?\n\s*nOuterCorr\s+)30;", r"\g<1>100;")
print("iqnils", root)
