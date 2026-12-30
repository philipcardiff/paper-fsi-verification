#!/usr/bin/env python3
"""Independent linear model of the pressure-pulse tube: axisymmetric elastic wall (Q2 finite elements, small strain, clamped ends) coupled to an
inviscid incompressible fluid (Q2 finite elements for the pressure), M u'' + K u = f p_in(t). No code shared with solids4foam, no fluid
viscosity, no numerical damping: the modal equations are integrated EXACTLY for a piecewise-linear p_in(t), or with BDF2 at a chosen step
(u'' = BDF2 of BDF2) to reproduce the damping of the finite volume runs.
usage: linear_tube.py <nz> <nr wall> <nr fluid> <out.npz> [E] [thickness]   (assembles and stores the modes)
module functions: response(npz, inlet table, t, dt=None) -> pressures at the nine probe stations, u_r and u_z at the wall stations"""
import sys
import numpy as np
import scipy.linalg as sl, scipy.sparse as sp, scipy.sparse.linalg as spl
R, L, RHOS, RHOF, NU, PIN = 0.005, 0.05, 1200.0, 1000.0, 0.3, 1333.2
GX, GW = np.polynomial.legendre.leggauss(3)
ST = np.array([0.005*k for k in range(1, 10)])
def sh(x): return np.array([x*(x-1)/2, 1-x*x, x*(x+1)/2]), np.array([x-.5, -2*x, x+.5])
def grid(r, z):
    """Q2 grid from element edges; node index (i_r, i_z) -> i_z*nr+i_r"""
    f = lambda e: np.sort(np.concatenate([e, .5*(e[1:]+e[:-1])]))
    return f(r), f(z)
def assemble(E, h, nz, nr, nf):
    lam, mu = E*NU/((1+NU)*(1-2*NU)), E/(2*(1+NU))
    ze = np.linspace(0, L, nz+1); rs, zs = grid(np.linspace(R, R+h, nr+1), ze)
    s = np.linspace(0, 1, nf+1); rf, zf = grid(R*(1-(1-s)**1.6), ze)      # fluid cells graded towards the wall
    C = np.array([[lam+2*mu, lam, lam, 0], [lam, lam+2*mu, lam, 0], [lam, lam, lam+2*mu, 0], [0, 0, 0, mu]])   # rr, tt, zz, rz
    NRs, NRf = len(rs), len(rf); I, J, V, W = [], [], [], []
    for a in range(nr):                                                     # wall: identical for every axial element
        r0, r1 = rs[2*a], rs[2*a+2]; hz = ze[1]; Ke, Me = np.zeros((18, 18)), np.zeros((18, 18))
        for x, wx in zip(GX, GW):
            nx, dx = sh(x); r = nx@rs[2*a:2*a+3]
            for y, wy in zip(GX, GW):
                ny, dy = sh(y); w = wx*wy*(r1-r0)*hz/4*r; N = np.outer(ny, nx).ravel(); Nr = np.outer(ny, dx*2/(r1-r0)).ravel(); Nz = np.outer(dy*2/hz, nx).ravel()
                B = np.zeros((4, 18)); B[0, ::2] = Nr; B[1, ::2] = N/r; B[2, 1::2] = Nz; B[3, ::2] = Nz; B[3, 1::2] = Nr
                Ke += w*B.T@C@B; Q = np.zeros((2, 18)); Q[0, ::2] = N; Q[1, 1::2] = N; Me += w*RHOS*Q.T@Q
        for b in range(nz):
            n = np.array([(2*b+j)*NRs+2*a+i for j in range(3) for i in range(3)]); d = np.stack([2*n, 2*n+1], 1).ravel()
            I.append(np.repeat(d, 18)); J.append(np.tile(d, 18)); V.append(Ke.ravel()); W.append(Me.ravel())
    I, J = np.concatenate(I), np.concatenate(J); nd = 2*NRs*len(zs)
    K = sp.csr_matrix((np.concatenate(V), (I, J)), (nd, nd)); M = sp.csr_matrix((np.concatenate(W), (I, J)), (nd, nd))
    I, J, V = [], [], []
    for a in range(nf):
        r0, r1 = rf[2*a], rf[2*a+2]; hz = ze[1]; Ke = np.zeros((9, 9))
        for x, wx in zip(GX, GW):
            nx, dx = sh(x); r = nx@rf[2*a:2*a+3]
            for y, wy in zip(GX, GW):
                ny, dy = sh(y); w = wx*wy*(r1-r0)*hz/4*r; Nr = np.outer(ny, dx*2/(r1-r0)).ravel(); Nz = np.outer(dy*2/hz, nx).ravel(); Ke += w*(np.outer(Nr, Nr)+np.outer(Nz, Nz))
        for b in range(nz):
            n = np.array([(2*b+j)*NRf+2*a+i for j in range(3) for i in range(3)]); I.append(np.repeat(n, 9)); J.append(np.tile(n, 9)); V.append(Ke.ravel())
    npf = NRf*len(zs); Kf = sp.csc_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), (npf, npf))
    I, J, V = [], [], []; Le = sum(wy*np.outer(sh(y)[0], sh(y)[0]) for y, wy in zip(GX, GW))*ze[1]/2*R    # interface line mass
    for b in range(nz):
        for i in range(3):
            for j in range(3): I.append(2*((2*b+i)*NRs)); J.append((2*b+j)*NRf+NRf-1); V.append(Le[i, j])
    G = sp.csc_matrix((V, (I, J)), (nd, npf))
    fr = np.arange(NRs, NRs*(len(zs)-1)); fr = np.stack([2*fr, 2*fr+1], 1).ravel(); pf = np.arange(NRf, NRf*(len(zs)-1))
    lift = np.zeros(npf); lift[:] = np.repeat(1-zs/L, NRf); f = (G@lift)[fr]
    ur = np.arange(1, len(zs)-1)*2*NRs; GT = G[:, pf].T.tocsc()[:, ur].toarray()                         # interface u_r dofs only
    X = spl.splu(Kf[pf][:, pf].tocsc()).solve(GT); Ma = RHOF*GT.T@X
    # sampling: axis probes at r = 0.7071 mm, wall stations at the inner surface
    rp = 0.0005*2**.5; a = min(np.searchsorted(rf[::2], rp, side="right")-1, nf-1); xi = 2*(rp-rf[2*a])/(rf[2*a+2]-rf[2*a])-1; Np = sh(xi)[0]
    S = np.zeros((9, len(pf)))
    for k, z in enumerate(ST):
        j = int(np.argmin(abs(zs-z))); assert abs(zs[j]-z) < 1e-9
        for i in range(3): S[k, (j-1)*NRf+2*a+i] = Np[i]
    P = -RHOF*S@X                                                                                          # p_a(probes) = P * ur''
    Mt = M[fr][:, fr].toarray(); q = {g: i for i, g in enumerate(fr)}; iu = np.array([q[u] for u in ur]); Mt[np.ix_(iu, iu)] += Ma
    w2, Phi = sl.eigh(K[fr][:, fr].toarray(), Mt, overwrite_a=True, overwrite_b=True, check_finite=False)
    sr = [q[2*int(np.argmin(abs(zs-z)))*NRs] for z in ST]
    return dict(w=np.sqrt(np.maximum(w2, 0)), g=Phi.T@f, P=P@Phi[iu], ur=Phi[sr], uz=Phi[np.array(sr)+1], shape=Phi[iu], shape_z=Phi[iu+1], zi=zs[1:-1],
                Phi=Phi[:, :1500].astype("f4"), NRs=NRs, h=h, E=E)
def response(d, table, t, dt=None, fmax=4e4):
    """table: [(time, p in Pa)] piecewise linear; first entry at t = 0 is a jump from 0. Exact if dt is None, else BDF2 with step dt (t = the steps)."""
    n = np.searchsorted(d["w"], 2*np.pi*fmax); w, g = d["w"][:n], d["g"][:n]; T, Q = map(np.array, zip(*table))
    pin = np.interp(t, T, Q)
    if dt is None:
        # superposition of a jump and of slope changes
        q = np.zeros((n, len(t))); a = np.zeros_like(q); s = np.diff(Q)/np.diff(T); ev = [(0.0, Q[0], s[0])]+[(T[i], 0.0, s[i]-s[i-1]) for i in range(1, len(s))]+[(T[-1], 0.0, -s[-1])]
        for t0, jump, ds in ev:
            x = np.maximum(t-t0, 0.0); on = t >= t0; wt = np.outer(w, x)
            if jump: q += jump*(1-np.cos(wt))/w[:, None]**2; a += jump*np.cos(wt)*on
            if ds: q += ds*(x/w[:, None]**2-np.sin(wt)/w[:, None]**3); a += ds*np.sin(wt)/w[:, None]
        q *= g[:, None]; a *= g[:, None]
    else:
        N = len(t); q, v, a = np.zeros((n, N)), np.zeros((n, N)), np.zeros((n, N)); z = np.zeros(n)
        for k in range(N):
            c0, c1, c2 = (1.0, -1.0, 0.0) if k == 0 else (1.5, -2.0, 0.5)
            q1, q2, v1, v2 = (q[:, k-1] if k > 0 else z), (q[:, k-2] if k > 1 else z), (v[:, k-1] if k > 0 else z), (v[:, k-2] if k > 1 else z)
            hq, hv = (c1*q1+c2*q2)/dt, (c1*v1+c2*v2)/dt     # v = c0 q/dt + hq ; a = c0 v/dt + hv
            q[:, k] = (g*pin[k]-c0/dt*hq-hv)/(c0*c0/dt**2+w*w); v[:, k] = c0*q[:, k]/dt+hq; a[:, k] = c0*v[:, k]/dt+hv
    p = d["P"][:, :n]@a+np.outer(1-ST/L, pin)
    return p, d["ur"][:, :n]@q, d["uz"][:, :n]@q
if __name__ == "__main__":
    nz, nr, nf = map(int, sys.argv[1:4]); E = float(sys.argv[5]) if len(sys.argv) > 5 else 3e5; h = float(sys.argv[6]) if len(sys.argv) > 6 else 1e-3
    d = assemble(E, h, nz, nr, nf); np.savez(sys.argv[4], **d); f = d["w"]/2/np.pi
    print("modes", len(f), "first frequencies (Hz)", f[:5].round(1), "below 40 kHz:", (f < 4e4).sum())
