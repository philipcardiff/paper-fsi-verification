#!/usr/bin/env python3
"""Manufactured solution: tolerance of the fluid outer loop, n = 64, dt = 0.005.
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
# 2. manufactured solution: residual control of the fluid outer loop, n = 64, dt = 0.005; o1: one corrector, no control (archived set-up)
for c in "RA":
    for k in range(3, 8):
        d = new(f"mms/{c}_rc1e-{k}", f"mms/V-{c}_n64_dt0.005"); sub(d/"system/fluid/fvSolution", r"(residualControl \{ U \{ tolerance )1e-5(; relTol 0; \} p \{ tolerance )1e-5;", rf"\g<1>1e-{k}\g<2>1e-{k};")
    new(f"mms/{c}_o1", f"mms/O1f-{c}-tol1e-6_n64_dt0.005")
