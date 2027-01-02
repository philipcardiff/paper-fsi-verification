#!/usr/bin/env python3
"""Ring: coupling-tolerance sweep, strong level, L2.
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
# 1. ring: coupling tolerance; Robin pressure and flux tolerances 10 x the coupling tolerance, as reported (1e-6, 1e-5, 1e-5)
for k in range(4, 9):
    d = new(f"ring/iqn_1e-{k}", "ring/wet_strong_iqnils_highOrder_m2_n100_p4"); sub(d/"constant/fsiProperties.iqnils", r"(outerCorrTolerance\s+)1e-6;", rf"\g<1>1e-{k};")
    d = new(f"ring/rn_1e-{k}", "ring/wet_strong_robin_highOrder_m2_n100_p4"); f = d/"constant/fsiProperties.robin"
    sub(f, r"(outerCorrTolerance\s+)1e-6;", rf"\g<1>1e-{k};")
    for q in ("robinPressureTolerance", "robinFluxTolerance"): sub(f, rf"({q}\s+)1e-5;", rf"\g<1>1e-{k-1};")
