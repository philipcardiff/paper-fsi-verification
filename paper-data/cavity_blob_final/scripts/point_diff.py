#!/usr/bin/env python3
"""Largest difference of the final fluid points between two runs, relative to the largest mesh displacement.
usage: point_diff.py <label> <run A> <run B> <time>   (serial or reconstructed, ascii)"""
import re, sys, math
def pts(p):
    return [tuple(map(float, m.split())) for m in re.findall(r"\(([-+0-9.eE]+ [-+0-9.eE]+ [-+0-9.eE]+)\)", open(p).read())]
lab, a, b, t = sys.argv[1:]
A, B = (pts(f"{r}/{t}/fluid/polyMesh/points") for r in (a, b)); O = pts(f"{a}/constant/fluid/polyMesh/points")
d = [math.dist(x, y) for x, y in zip(A, B)]; m = [max(math.dist(x, o) for x, o in zip(P, O)) for P in (A, B)]
print(f"{lab}: points {len(A)}, largest difference {max(d):.3e} m, rms {math.sqrt(sum(x*x for x in d)/len(d)):.1e} m, largest mesh displacement old/new {m[0]:.5g}/{m[1]:.5g} m")
