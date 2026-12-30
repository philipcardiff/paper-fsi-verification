"""(1) Branches f(k) of the infinite fluid-filled tube (elastic wall, inviscid incompressible fluid, axisymmetric), by 1-D quadratic elements across the wall:
u_r = U(r) cos(kz), u_z = W(r) sin(kz), fluid added mass rho R I0(kR)/(kR I1(kR)) at r = R.  (2) modal spectrum of the axis pressure in the clamped tube."""
import sys; from pathlib import Path; sys.dont_write_bytecode = True
import numpy as np, scipy.linalg as sl
from scipy.special import ive
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import linear_tube as lt
from linear_tube import R, NU, RHOS, RHOF, GX, GW, sh
def branches(k, E=3e5, h=1e-3, n=12, fluid=True):
    lam, mu = E*NU/((1+NU)*(1-2*NU)), E/(2*(1+NU)); e = np.linspace(R, R+h, n+1); N = 2*n+1; K, M = np.zeros((2*N, 2*N)), np.zeros((2*N, 2*N))
    C = np.array([[lam+2*mu, lam, lam, 0], [lam, lam+2*mu, lam, 0], [lam, lam, lam+2*mu, 0], [0, 0, 0, mu]])
    for a in range(n):
        d = np.arange(4*a, 4*a+6)
        for x, wx in zip(GX, GW):
            s, ds = sh(x); r = e[a]+(x+1)*(e[a+1]-e[a])/2; w = wx*(e[a+1]-e[a])/2*r; ds = ds*2/(e[a+1]-e[a])
            B = np.zeros((4, 6)); B[0, ::2] = ds; B[1, ::2] = s/r; B[2, 1::2] = k*s; B[3, ::2] = -k*s; B[3, 1::2] = ds   # cos/sin factors drop
            K[np.ix_(d, d)] += w*B.T@C@B; Q = np.zeros((2, 6)); Q[0, ::2] = s; Q[1, 1::2] = s; M[np.ix_(d, d)] += w*RHOS*Q.T@Q
    if fluid: M[0, 0] += RHOF*R*R*ive(0, k*R)/(k*R*ive(1, k*R))
    w2, v = sl.eigh(K, M); return np.sqrt(np.maximum(w2, 0))/2/np.pi, v
if __name__ == "__main__":
    mu = 3e5/2.6; cs, cl = np.sqrt(mu/RHOS), np.sqrt(3e5*(1-NU)/((1+NU)*(1-2*NU))/RHOS)
    print("shear speed %.2f, 2h/c_s = %.4f ms; longitudinal speed %.2f, 4h/c_l = %.4f ms" % (cs, 2e3*1e-3/cs, cl, 4e3*1e-3/cl))
    print("k (1/m), wavelength (mm), first five branches (kHz)")
    for k in (5, 63, 125, 250, 500, 750, 1000, 1250, 1500, 2000, 3000): f, _ = branches(k); print(f"{k:6d} {2e3*np.pi/k:8.2f} ", (f[:5]/1e3).round(3))
    d = dict(np.load(H.parent/"linear.npz")); f = d["w"]/2/np.pi
    for i in (3, 4, 5):
        c = d["P"][i]*d["g"]*1333.2; o = np.argsort(-abs(c)*((f > 2500) & (f < 2e4)))[:14]; o = o[np.argsort(f[o])]
        print("z = %d mm: largest axis-pressure modes above 2.5 kHz: " % (5*(i+1)) + ", ".join("%.0f Hz %+.1f Pa" % (f[j], c[j]) for j in o))
        b = [(0, 1), (1, 2.5), (2.5, 4), (4, 4.6), (4.6, 5.2), (5.2, 6), (6, 8), (8, 12), (12, 20)]
        print("   sum |modal amplitude| (Pa) by band kHz: " + "  ".join("%g-%g: %.1f" % (*q, abs(c[(f >= 1e3*q[0]) & (f < 1e3*q[1])]).sum()) for q in b))
