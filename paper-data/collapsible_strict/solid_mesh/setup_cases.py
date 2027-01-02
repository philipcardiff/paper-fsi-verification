#!/usr/bin/env python3
"""Collapsible channel, L1: solid mesh and reconstruction.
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
# 4. collapsible channel, L1, Robin-Neumann: solid mesh and reconstruction. Conformal interface (80 faces): direct map, as the driver does
def coll(n, kind, N):
    d = new(f"coll/S{n}_{kind}_dt{N}", "collapsible/L1"); sub(d/"system/solid/blockMeshDict", r"\(160 8 1\)", f"({n} 8 1)")
    sub(d/"system/controlDict", r"^(deltaT\s+)[^;]+;", rf"\g<1>{1/N:g};")
    if n == 80: sub(d/"constant/fsiProperties.robin", r"(interfaceTransferMethod\s+)AMI;", r"\1directMap;")
for n in (80, 320, 640): coll(n, "highOrder", 160)
for n in (80, 160, 320, 640): coll(n, "linear", 160)
for n, k in ((80, "highOrder"), (80, "linear"), (640, "highOrder")): coll(n, k, 40)
