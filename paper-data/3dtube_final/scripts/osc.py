"""Oscillation of the axis pressure on the slow rise: signal minus its centred 0.4 ms average (cp_averaged.py of the paper), from 0.6 ms until 0.2 ms before
the average passes half the inlet pressure. Shared by the FV probe files and the linear model."""
import importlib.util, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location("cp", Path(__file__).resolve().parents[2]/"3dtube_axisymmetric/scripts/cp_averaged.py"); cp = importlib.util.module_from_spec(_s); _s.loader.exec_module(cp)
P = cp.P_IN
def hist(t, p): return [list(zip(t, p[i])) for i in range(9)]
def metrics(H, fit=None):
    """per station: max |d| (% of inlet pressure), rms (%), period (ms, zero crossings); plus c_p raw and averaged"""
    out = []
    for i in range(9):
        h = H[i]; m = cp.moving_average(h, 4e-4); t1 = cp.arrival_time(m, .5*P)-2e-4
        d = np.array([(t, v-w) for (t, v), (_, w) in zip(h, m) if 6e-4 <= t <= t1])
        if len(d) < 10: out.append((np.nan,)*3); continue
        t, v = d.T; s = np.where(v[:-1]*v[1:] < 0)[0]; z = t[s]-v[s]*(t[s+1]-t[s])/(v[s+1]-v[s])
        out.append((100*abs(v).max()/P, 100*np.sqrt((v**2).mean())/P, 2e3*(z[-1]-z[0])/(len(z)-1) if len(z) > 2 else np.nan))
    return np.array(out), cp.c_p(H, 0)[0], cp.c_p(H, 4e-4)[0]
def show(l, H):
    o, a, b = metrics(H); f = o[1:8]
    print(f"{l:22s} max10-40 {np.nanmax(f[:,0]):6.3f}  z15 {o[2][0]:.3f} z20 {o[3][0]:.3f} z25 {o[4][0]:.3f} z30 {o[5][0]:.3f} | rms15-30 "+" ".join(f"{x:.3f}" for x in o[2:6, 1])+" | T25 %.4f T20 %.4f | c_p %.4f %.4f" % (o[4][2], o[3][2], a, b))
RAMP = [(0, P), (3e-3, P), (3.1e-3, 0), (1e-2, 0)]
INST = [(0, P), (3e-3, P), (3.0000001e-3, 0), (1e-2, 0)]
_n = 600; SMOOTH = [(k*6e-4/_n, P*.5*(1-np.cos(np.pi*k/_n))) for k in range(_n+1)]+[(3e-3, P), (3.1e-3, 0), (1e-2, 0)]
_q = SMOOTH[:_n+1]; SMOOTH2 = _q+[(3e-3+t, P-p) for t, p in _q]+[(1e-2, 0)]
