"""In-plane statistics of a 2-D Gmsh msh2 mesh: element counts, in-plane aspect
ratio (longest/shortest edge), first cell at the flag-tip corners, and the
median sqrt(area) in regions (for the effective refinement ratio by region)."""
import sys, numpy as np
def read(p):
    L = open(p).read().split("\n"); i = 0; nodes = {}; el = []
    while i < len(L):
        t = L[i].strip()
        if t == "$Nodes":
            n = int(L[i+1])
            for x in L[i+2:i+2+n]:
                a = x.split(); nodes[int(a[0])] = (float(a[1]), float(a[2]))
            i += n+2
        elif t == "$Elements":
            n = int(L[i+1])
            for x in L[i+2:i+2+n]:
                a = list(map(int, x.split()))
                if a[1] in (2, 3): el.append(a[3+a[2]:])
            i += n+2
        else: i += 1
    return nodes, el
nodes, el = read(sys.argv[1])
ar = []; cen = []; h = []
for e in el:
    P = np.array([nodes[k] for k in e])
    E = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
    ar.append(E.max()/E.min()); cen.append(P.mean(0))
    x, y = P[:, 0], P[:, 1]
    h.append(np.sqrt(abs(0.5*np.sum(x*np.roll(y, -1) - np.roll(x, -1)*y))))
ar, cen, h = np.array(ar), np.array(cen), np.array(h)
nq = sum(len(e) == 4 for e in el); nt = len(el) - nq
k = ar.argmax()
print(f"elements {len(el)} quads {nq} tris {nt}; in-plane aspect max {ar.max():.2f} at ({cen[k,0]:.4f},{cen[k,1]:.4f}), p99 {np.percentile(ar,99):.2f}")
X = np.array(list(nodes.values()))
for c in ((0.6, 0.21), (0.6, 0.19)):
    d = np.linalg.norm(X - c, axis=1); d = np.sort(d[d > 1e-9])
    # first node off the corner along the normal / tangential lines
    on_x = X[(abs(X[:, 0] - c[0]) < 1e-9) & (abs(X[:, 1] - c[1]) > 1e-9)]
    on_y = X[(abs(X[:, 1] - c[1]) < 1e-9) & (X[:, 0] > c[0] + 1e-9)]
    dy = np.min(abs(on_x[:, 1] - c[1]) if c[1] > 0.2 else abs(on_x[:, 1] - c[1]))
    up = on_x[(on_x[:, 1] - c[1]) * (1 if c[1] > 0.2 else -1) > 0]
    print(f"corner {c}: first cell normal to the flag side {np.min(abs(up[:,1]-c[1]))*1e3:.4f} mm, "
          f"normal to the end face {np.min(on_y[:,0]-c[0])*1e3:.4f} mm")
regions = {
    "tip corner box (0.6-0.604, 0.206-0.214)": (cen[:, 0] > 0.6) & (cen[:, 0] < 0.604) & (abs(cen[:, 1] - 0.21) < 0.004),
    "collar flag top (0.3-0.55, 0.21-0.214)": (cen[:, 0] > 0.3) & (cen[:, 0] < 0.55) & (cen[:, 1] > 0.21) & (cen[:, 1] < 0.214),
    "near wake (0.61-0.7, 0.15-0.25)": (cen[:, 0] > 0.61) & (cen[:, 0] < 0.7) & (abs(cen[:, 1] - 0.2) < 0.05),
    "wake band (0.8-1.4, 0.12-0.28)": (cen[:, 0] > 0.8) & (cen[:, 0] < 1.4) & (abs(cen[:, 1] - 0.2) < 0.08),
    "far field (1.7-2.4)": (cen[:, 0] > 1.7) & (cen[:, 0] < 2.4) & (cen[:, 1] > 0.01) & (cen[:, 1] < 0.4),
    "wall strip bottom (0-2.5, y<0.008)": cen[:, 1] < 0.008,
}
for n, m in regions.items():
    print(f"region {n}: cells {m.sum()} median h {np.median(h[m])*1e3:.4f} mm")
