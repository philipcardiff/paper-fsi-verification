"""Oscillation of every wedge run against the linear model with BDF2 (or Euler) at the same time step, and against its exact time solution."""
import json, sys; from pathlib import Path; sys.dont_write_bytecode = True
import numpy as np
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import linear_tube as lt, osc
D = H.parent; d = dict(np.load(D/"linear.npz"))   # linear.npz: written by linear_tube.py, see the README
T = {"ramp": osc.RAMP, "instant": osc.INST, "smooth": osc.SMOOTH, "smooth2": osc.SMOOTH2}; memo = {}
def euler(d, table, t, dt, fmax=4e4):
    n = np.searchsorted(d["w"], 2*np.pi*fmax); w, g = d["w"][:n], d["g"][:n]; pin = np.interp(t, *map(np.array, zip(*table))); N = len(t); q, v, a = (np.zeros((n, N)) for _ in range(3)); q0 = v0 = np.zeros(n)
    for k in range(N): q[:, k] = (g*pin[k]+q0/dt**2+v0/dt)/(1/dt**2+w*w); v[:, k] = (q[:, k]-q0)/dt; a[:, k] = (v[:, k]-v0)/dt; q0, v0 = q[:, k], v[:, k]
    return d["P"][:, :n]@a+np.outer(1-lt.ST/lt.L, pin), None, None
def model(inlet, scheme, dt):
    k = (inlet, scheme, dt)
    if k not in memo:
        s = dt or 1e-6; t = np.arange(1, round(.0103/s)+1)*s; memo[k] = osc.hist(t, (euler if scheme == "Euler" else lt.response)(d, T[inlet], t, dt)[0])
    return memo[k]
def dev(H, i, t0, t1):
    h = H[i]; m = osc.cp.moving_average(h, 4e-4); return np.array([(t, v-w) for (t, v), (_, w) in zip(h, m) if t0 <= t <= t1]).T
def corr(A, B, i):
    """best correlation over a small time shift of the deviations over 0.6 ms .. arrival-0.2 ms, and the amplitude ratio (rms)"""
    t1 = osc.cp.arrival_time(osc.cp.moving_average(A[i], 4e-4), .5*osc.P)-2e-4; a = dev(A, i, 6e-4, t1); b = dev(B, i, 3e-4, t1+3e-4); best = (0, 0)
    for s in np.linspace(-1e-4, 1e-4, 81): best = max(best, (np.corrcoef(a[1], np.interp(a[0]+s, *b))[0, 1], s))
    return best[0], best[1]*1e6, np.sqrt((a[1]**2).mean()/(np.interp(a[0]+best[1], *b)**2).mean())
osc.show("linear, exact in time", model("ramp", "exact", None))
for c in sorted((D/"wedge").iterdir()):
    f = c/"axis_pressure.p.xz"; m = json.loads((c/"axi_settings.json").read_text()) if (c/"qoi.csv").exists() else None
    if not m or "smoke" in c.name: continue
    A = osc.cp.read_openfoam(str(f)); B = model(m["inlet"], m["time_scheme"], m["delta_t_s"]); print(); osc.show(c.name, A); osc.show("  linear, same scheme", B)
    if m["time_scheme"] == "backward": print("   correlation, shift (us), rms ratio FV/linear at z=15,20,25,30: "+"; ".join("%.3f %+.0f %.2f" % corr(A, B, i) for i in (2, 3, 4, 5)))
