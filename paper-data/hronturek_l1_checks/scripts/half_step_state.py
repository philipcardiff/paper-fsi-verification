#!/usr/bin/env python3
"""Rewrite the old-time levels of a decomposed FSI restart state for a halved time step.

half_step_state.py <case> <time>

State written at step 2h: solid D(t), D_0 = D(t-2h), D_0_0 = D(t-4h), D_0_0_0 = D(t-6h); fluid U_0, Uf_0, V0 at t-2h,
and the plate face centres at t-2h (oldFaceCentres) and t-4h. On a restart OpenFOAM takes the levels as equally spaced
by the step of controlDict (h), so each old level is replaced by its value at the new spacing:
  solid: D_0 = D(t-h), D_0_0 = D(t-2h), D_0_0_0 = D(t-3h), cubic Lagrange interpolation in time;
  fluid: U_0, Uf_0, V0, oldFaceCentres at t-h, mean of t and t-2h. The mesh flux meshPhi (a rate) is unchanged, so
         V(t) - V(t-h) = h*rate still holds (geometric conservation). oldOldFaceCentres is not used after a restart.
"""
import re, sys
from pathlib import Path
import numpy as np

NC = {b"scalar": 1, b"vector": 3, b"symmTensor": 6, b"tensor": 9}
PAT = re.compile(rb"List<(scalar|vector|symmTensor|tensor)>\s*(\d+)\s*\(")


def parse(path):
    """[(text, None) | (None, array)] with every binary list as an array"""
    b = path.read_bytes(); assert b"format      binary" in b[:1500], path
    out, i = [], 0
    while True:
        m = PAT.search(b, i)
        if not m:
            out.append(b[i:]); return out
        n = int(m[2])*NC[m[1]]
        if n == 0:                       # "0()" : text
            out.append(b[i:m.end()]); out.append(np.zeros(0)); i = m.end(); continue
        out.append(b[i:m.end()]); out.append(np.frombuffer(b, "<f8", n, m.end())); i = m.end() + 8*n
        assert b[i:i+1] == b")", path


def write(path, parts):
    path.write_bytes(b"".join(p if isinstance(p, bytes) else np.asarray(p, "<f8").tobytes() for p in parts))


def key(parts):
    """arrays labelled by order within (patch entry name)"""
    k, res = [], {}
    pos = 0
    for a, b in zip(parts[0::2], parts[1::2]):
        name = re.findall(rb"(\w+)\s+nonuniform\s*$", a[:a.rfind(b"List<")])
        patch = re.findall(rb"\n    ([\w.]+)\n    \{", a)
        if patch: pos = patch[-1]
        res[(pos, name[-1] if name else b"list")] = b
    return res


def combine(target, sources, weights, names=(b"internalField", b"value")):
    T = parse(target); S = [key(parse(s)) for s in sources]; K = list(key(T))
    for j, k in enumerate(K):
        if k[1] in names and T[2*j+1].size:
            new = sum(w*s[k] for w, s in zip(weights, S)); assert new.shape == T[2*j+1].shape
            T[2*j+1] = new
    return T


def lagrange(x, nodes):
    return [np.prod([(x-b)/(a-b) for b in nodes if b != a]) for a in nodes]


def plate_centres(case, proc, t):
    pm = case/proc/"constant/fluid/polyMesh"
    pts = parse(case/proc/t/"fluid/polyMesh/points" if (case/proc/t/"fluid/polyMesh/points").exists() else pm/"points")
    b = (case/proc/t/"fluid/polyMesh/points").read_bytes()
    m = re.search(rb"\n(\d+)\s*\(", b[b.find(b"// * *"):] if b"// * *" in b else b)
    base = b.find(b"// * *") if b"// * *" in b else 0
    n = int(m[1]); P = np.frombuffer(b, "<f8", 3*n, base + m.end()).reshape(-1, 3)
    bd = (pm/"boundary").read_text(); e = re.search(r"\bplate\s*\{(.*?)\}", bd, re.S)
    if not e: return None
    nf, sf = int(re.search(r"nFaces\s+(\d+)", e[1])[1]), int(re.search(r"startFace\s+(\d+)", e[1])[1])
    if nf == 0: return np.zeros(0)
    f = (pm/"faces").read_bytes(); assert b"faceCompactList" in f[:1500] and b"label=32" in f[:1500]
    i = f.find(b"// * *"); m = re.search(rb"\n(\d+)\s*\(", f[i:]); no = int(m[1]); i += m.end()
    off = np.frombuffer(f, "<i4", no, i); i += 4*no
    m = re.search(rb"(\d+)\s*\(", f[i:]); lab = np.frombuffer(f, "<i4", int(m[1]), i + m.end())
    c = np.array([P[lab[off[k]:off[k+1]]].mean(axis=0) for k in range(sf, sf+nf)])
    assert set(np.diff(off)[sf:sf+nf]) == {4}
    return c.ravel()


def main():
    case, t = Path(sys.argv[1]), sys.argv[2]
    chk = 0.0
    for d in sorted(case.glob("processor*")):
        s, f = d/t/"solid", d/t/"fluid"
        lev = [s/"D", s/"D_0", s/"D_0_0", s/"D_0_0_0"]
        new = {q: combine(q, lev, lagrange(x, (0, -2, -4, -6))) for q, x in ((lev[1], -1), (lev[2], -2), (lev[3], -3))}
        for a, b in ((f/"U_0", f/"U"), (f/"Uf_0", f/"Uf")):
            new[a] = combine(a, (b, a), (0.5, 0.5))
        # V0: V(t) from V0 and the volume at t is not stored; use V(t) = V(t-2h) + 2h*sum(meshPhi), i.e. V(t-h) = V0 + h*div
        V = parse(f/"V0"); mp = key(parse(f/"meshPhi")); pm = case/d.name/"constant/fluid/polyMesh"
        def labels(name):
            b = (pm/name).read_bytes(); i = b.find(b"// * *"); m = re.search(rb"\n(\d+)\s*\(", b[i:]); return np.frombuffer(b, "<i4", int(m[1]), i+m.end())
        own, nei = labels("owner"), labels("neighbour"); n = V[1].size; div = np.zeros(n); fi = mp[(0, b"internalField")]
        np.add.at(div, own[:nei.size], fi); np.add.at(div, nei, -fi)
        for name, body in re.findall(r"\n    ([\w.]+)\s*\{(.*?)\}", (pm/"boundary").read_text(), re.S):
            v = mp.get((name.encode(), b"value"))
            if v is not None and v.size:
                sf = int(re.search(r"startFace\s+(\d+)", body)[1]); np.add.at(div, own[sf:sf+v.size], v)
        h = float(sys.argv[3]); V[1] = V[1] + h*div; new[f/"V0"] = V
        chk = max(chk, np.abs(h*div/V[1]).max())
        for q in ("U",):   # the entry of U_0 is stale and not used after a restart
            T = new.get(f/q) or parse(f/q); K = list(key(T)); kk = (b"plate", b"oldFaceCentres")
            if kk in K:
                j = K.index(kk); c = plate_centres(case, d.name, t)
                if c is not None and c.size:
                    dmax = np.abs(c - T[2*j+1]).max(); assert dmax < 2e-3, dmax
                    T[2*j+1] = 0.5*(c + T[2*j+1])
            new[f/q] = T
        for p, T in new.items(): write(p, T)
    print("old levels rewritten for the half step", case, t, "largest relative volume change per half step %.2e" % chk)


main()
