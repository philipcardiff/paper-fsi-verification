#!/usr/bin/env python3
"""Converged mesh motion, as in the recommended 3-D runs L1-L4: cellMotionU relTol 0 (absolute tolerance 1e-9). usage: motiontol.py <case root>"""
import re, sys
from pathlib import Path
f = Path(sys.argv[1])/"system/fluid/fvSolution"; t = f.read_text()
t, n = re.subn(r"(cellMotionU\s*\{[^}]*?tolerance\s+1e-09;\s*relTol\s+)0\.001;", r"\g<1>0;", t); assert n == 1, n
f.write_text(t); print("cellMotionU relTol 0:", f)
