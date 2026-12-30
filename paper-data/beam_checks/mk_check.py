#!/usr/bin/env python3
"""Iterative and temporal checks of the reported beam set-up. usage: mk_check.py <reported case (L?_fd)> <new case> tol4|tol7|dt2
 tol4: coupling tolerance 1e-4, absolute floor 1e-11 m (both 10 x). dt2: time step halved.
 tol7: coupling tolerance 1e-7, floor 1e-14 m, IQN-ILS minSignificant 1e-14 (both 100 x lower; secants below minSignificant are dropped, which stalls the
       iteration near it), fluid p and U 1e-12, mesh motion 1e-14, outer-loop residual control 1e-8, solid Newton rtol and stol 1e-9."""
import re, shutil, sys
from pathlib import Path
src, new, v = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
assert not new.exists(); new.mkdir(parents=True)
for d in ("0", "constant", "system"): shutil.copytree(src/d, new/d, ignore=shutil.ignore_patterns("polyMesh", "*.withDefaultValues", "patchDict"))
def sub(p, pat, rep, n=1):
    t = p.read_text(); t, c = re.subn(pat, rep, t, flags=re.M); assert c == n, (p, pat, c); p.write_text(t)
c, f, fl, so = new/"system/controlDict", new/"constant/fsiProperties", new/"system/fluid/fvSolution", new/"system/solid/fvSolution"
sub(c, r"^startFrom .*;", "startFrom       startTime;"); sub(c, r"^endTime .*;", "endTime         12;")
def fsi(tol, floor):
    sub(f, r"^(\s*outerCorrTolerance )\S+;", rf"\g<1>{tol};"); sub(f, r"^(\s*outerCorrAbsoluteTolerance )\S+;", rf"\g<1>{floor};")
if v == "tol4": fsi("1e-4", "1e-11")
elif v == "tol7":
    fsi("1e-7", "1e-14"); sub(f, r"^(\s*minSignificant )\S+;", r"\g<1>1e-14;")
    t = fl.read_text()
    for k, x in (('"p|pFinal"', "1e-12"), ('"U|UFinal"', "1e-12"), ('"cellMotionU|cellDisplacement"', "1e-14")):
        i = t.index(k); j = t.index("}", i); b, n = re.subn(r"(tolerance\s+)\S+;", rf"\g<1>{x};", t[i:j]); assert n == 1; t = t[:i]+b+t[j:]
    i = t.index("residualControl"); b, n = re.subn(r"(tolerance\s+)1e-6;", r"\g<1>1e-8;", t[i:]); assert n == 2; fl.write_text(t[:i]+b)
    sub(so, r'^(\s*snes_rtol\s+)"[^"]*";', r'\g<1>"1e-9";'); sub(so, r'^(\s*snes_stol\s+)"[^"]*";', r'\g<1>"1e-9";')
elif v == "dt2": sub(c, r"^deltaT .*;", "deltaT          0.003125;"); sub(c, r"^writeInterval .*;", "writeInterval   160;")
print("made", new, v)
