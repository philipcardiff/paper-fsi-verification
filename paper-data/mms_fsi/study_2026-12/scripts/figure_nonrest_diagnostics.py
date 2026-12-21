#!/usr/bin/env python3
"""Multi-panel convergence figure of the MMS revision study.

  figure.py <collected_dir> <out.pdf> [--png preview.png]

Panels (full text width, 427 pt):
 (a) iterative convergence: relative change of the L2 errors, either-measure -> all-measure (1e-6) and
     1e-6 -> 1e-7, against the level-to-level change, Aitken and Robin-Neumann;
 (b) spatial: L2 errors at t = 0.4 with the temporal error extrapolated out (dt = 1.25e-3 and 6.25e-4);
 (c) temporal: differences of successive dt solutions on n = 128 (exact old-time solid levels);
 (d) start-up: temporal differences of the solid velocity and fluid pressure on n = 128, paper MMS with
     exact old-time levels / with normal start-up, and the sin^4 MMS with normal start-up;
 (e) ddtCorr: combined refinement, fluid U and p, ddtCorr no / yes;
 (f) settings removed one at a time (combined refinement): fluid p and solid D.
"""
import csv
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "figstyle"))
import figstyle  # noqa: E402

figstyle.use()
import matplotlib.pyplot as plt  # noqa: E402

C = sys.argv[1]
OUT = sys.argv[2]
PNG = sys.argv[sys.argv.index("--png") + 1] if "--png" in sys.argv else None
err = list(csv.DictReader(open(os.path.join(C, "errors.csv"))))
td = list(csv.DictReader(open(os.path.join(C, "tdiff.csv"))))
se = list(csv.DictReader(open(os.path.join(C, "sextrap.csv"))))
col = figstyle.OKABE_ITO
NS = [16, 32, 64, 128]
QLAB = {"U": r"$\mathbf{v}_F$", "p": r"$p_F$", "D": r"$\mathbf{D}_S$", "Us": r"$\dot{\mathbf{D}}_S$",
        "intTrac": r"$\mathbf{t}^\Gamma$", "intD": r"$\mathbf{D}_S^\Gamma$"}
QCOL = {"U": col[0], "p": col[1], "D": col[2], "Us": col[3], "intTrac": col[4], "intD": col[5]}


def e(series, n, q, dt=None, t="0.4"):
    dt = 0.32 / n if dt is None else dt
    for r in err:
        if r["series"] == series and int(r["n"]) == n and r["time"] == t and abs(float(r["dt"]) - dt) < 1e-12:
            return float(r[q + "_L2"])
    return None


def slope(ax, x0, y0, p, w=2.0, label=True, up=False):
    x1 = x0 * w
    y1 = y0 * w ** p
    ax.plot([x0, x1, x1 if not up else x0, x0], [y0, y1, y0 if not up else y1, y0], color="0.4", lw=0.6)
    if label:
        ax.text(x1 * 1.05, (y0 * y1) ** 0.5, str(p), fontsize=6, color="0.3", va="center")


fig, axs = plt.subplots(2, 3, figsize=(figstyle.TEXTWIDTH, 0.62 * figstyle.TEXTWIDTH))
ax = axs.ravel()

# (a) iterative
a = ax[0]
for cpl, mk in (("A", "o"), ("R", "s")):
    for q in ("U", "p", "D", "intTrac"):
        ys = []
        for n in NS:
            x6, l6 = e("c-%s-all6" % cpl, n, q), e("c-%s-leg6" % cpl, n, q)
            ys.append(abs(x6 - l6) / x6 if x6 and l6 and x6 != l6 else None)
        xs = [n for n, y in zip(NS, ys) if y]
        if xs:
            a.plot(xs, [y for y in ys if y], marker=mk, color=QCOL[q], ls="-" if cpl == "A" else "--",
                   mfc="none" if cpl == "R" else QCOL[q])
        ys7 = []
        for n in (64, 128):
            x6, x7 = e("c-%s-all6" % cpl, n, q), e("c-%s-all7" % cpl, n, q)
            ys7.append(abs(x7 - x6) / x6 if x6 and x7 else None)
        a.plot([n for n, y in zip((64, 128), ys7) if y], [y for y in ys7 if y], marker=mk, color=QCOL[q],
               ls=":", mfc="white", ms=2.5)
lev = [abs(e("c-A-all6", n, "U") - e("c-A-all6", 2 * n, "U")) / e("c-A-all6", 2 * n, "U") for n in (16, 32, 64)]
a.plot([32, 64, 128], lev, color="0.5", lw=2.5, alpha=0.4)
a.text(34, lev[0] * 0.25, "level-to-level change", fontsize=5.5, color="0.4")
a.set(xscale="log", yscale="log", xlabel="$n$", ylabel="relative change of L2 error", title="(a) iterative")
a.set_xticks(NS, [str(n) for n in NS])

# (b) spatial, temporal error removed
b = ax[1]
for lab, ls, mk in (("s-A", "-", "o"), ("s-R", "--", "s")):
    for q in ("U", "p", "D", "intTrac"):
        pts = sorted((int(r["n"]), float(r["L2_extrap"])) for r in se if r["label"] == lab and r["quantity"] == q)
        if pts:
            b.plot([2.0 / n for n, _ in pts], [v for _, v in pts], ls=ls, marker=mk, color=QCOL[q],
                   mfc="none" if lab == "s-R" else QCOL[q], label=QLAB[q] if lab == "s-A" else None)
slope(b, 2.0 / 128, 1.5e-5, 2)
b.set(xscale="log", yscale="log", xlabel="$h$", ylabel="L2 error", title=r"(b) space ($\Delta t\to 0$)")
b.legend(loc="lower right", ncol=2, handlelength=1.5, columnspacing=0.8)

# (c) temporal on n128
c = ax[2]
for lab, ls, mk in (("A-n128", "-", "o"), ("R-n128", "--", "s")):
    for q in ("U", "p", "D", "Us", "intTrac"):
        pts = sorted((float(r["dt_fine"]), float(r["diff_L2"])) for r in td if r["label"] == lab and r["quantity"] == q)
        if pts:
            c.plot([x for x, _ in pts], [v for _, v in pts], ls=ls, marker=mk, color=QCOL[q],
                   mfc="none" if lab.startswith("R") else QCOL[q], label=QLAB[q] if lab == "A-n128" else None)
slope(c, 1.6e-3, 1e-5, 2)
c.set(xscale="log", yscale="log", xlabel=r"$\Delta t$", ylabel=r"$\|e_{\Delta t}-e_{\Delta t/2}\|_2$",
      title="(c) time, $n = 128$")
c.legend(loc="upper left", ncol=2, handlelength=1.5, columnspacing=0.8)

# (d) start-up
d = ax[3]
for lab, name, mk in (("A-n128", "exact old times", "o"), ("A-ns-n128", "normal start-up", "v"),
                      ("A-sin4-n128", r"$\sin^4$ ramp, normal", "D")):
    for q, ls in (("Us", "-"), ("p", "--")):
        pts = sorted((float(r["dt_fine"]), float(r["diff_L2"])) for r in td if r["label"] == lab and r["quantity"] == q)
        if pts:
            d.plot([x for x, _ in pts], [v for _, v in pts], ls=ls, marker=mk, color=QCOL[q],
                   label=name if q == "Us" else None, mfc={"o": QCOL[q], "v": "none", "D": "white"}[mk])
slope(d, 1.5e-3, 3.5e-5, 2)
slope(d, 4.5e-3, 1.0e-4, 1)
d.set(xscale="log", yscale="log", xlabel=r"$\Delta t$", ylabel=r"$\|e_{\Delta t}-e_{\Delta t/2}\|_2$",
      title=r"(d) start-up: $\dot{\mathbf{D}}_S$ (solid), $p_F$ (dashed)")

# (e) ddtCorr
f = ax[4]
for s, ls, name in (("c-A-all6", "-", "ddtCorr no"), ("c-A-ddtc", "--", "ddtCorr yes")):
    for q in ("U", "p"):
        f.plot([2.0 / n for n in NS], [e(s, n, q) for n in NS], ls=ls, marker="o", color=QCOL[q],
               mfc=QCOL[q] if ls == "-" else "none", label="%s, %s" % (QLAB[q], name))
slope(f, 2.0 / 128, 4e-4, 2)
f.set(xscale="log", yscale="log", xlabel=r"$h$ ($\Delta t = 0.32/n$)", ylabel="L2 error",
      title="(e) ddtCorr, Aitken")
f.legend(loc="upper left", fontsize=6, handlelength=1.5)

# (f) settings removed one at a time
g = ax[5]
for s, name, mk in (("c-A-all6", "final", "o"), ("c-A-noFC", "no flux-consistent outlet", "v"),
                    ("c-A-noSSG", "no surface-gradient area", "^"), ("c-A-nO1", "one outer corrector", "x"),
                    ("c-A-ns", "normal start-up", "D")):
    for q, ls in (("p", "--"), ("Us", "-")):
        ys = [e(s, n, q) for n in NS]
        g.plot([2.0 / n for n in NS], ys, ls=ls, marker=mk, color=QCOL[q], mfc="none" if s != "c-A-all6" else QCOL[q],
               label=name if q == "p" else None, ms=3)
slope(g, 2.0 / 128, 1.0e-4, 2)
g.set(xscale="log", yscale="log", xlabel=r"$h$ ($\Delta t = 0.32/n$)", ylabel="L2 error",
      title=r"(f) settings: $p_F$ (dashed), $\dot{\mathbf{D}}_S$")

from matplotlib.ticker import NullFormatter, LogLocator  # noqa: E402
for x in ax:
    for axis in (x.xaxis, x.yaxis):
        axis.set_minor_formatter(NullFormatter())
        axis.set_major_locator(LogLocator(base=10, numticks=12))
a.set_xticks(NS, [str(n) for n in NS])
a.xaxis.set_minor_locator(LogLocator(base=10, subs=(), numticks=1))
from matplotlib.lines import Line2D  # noqa: E402
a.legend(handles=[Line2D([], [], color="0.2", ls="-", marker="o", ms=2.5, label="Aitken: either$\\to$all"),
                  Line2D([], [], color="0.2", ls=":", marker="o", mfc="white", ms=2.5, label="all: $10^{-6}\\to10^{-7}$"),
                  Line2D([], [], color="0.2", ls=":", marker="s", mfc="white", ms=2.5, label="Robin: $10^{-6}\\to10^{-7}$")],
         loc="upper left", bbox_to_anchor=(0.0, 0.82), fontsize=5.2, handlelength=1.8)
d.legend(loc="upper left", fontsize=5.5, handlelength=1.5)
d.set_ylim(top=0.3)
g.set_ylim(top=1.0)
g.legend(loc="upper left", fontsize=5.2, handlelength=1.5)
fig.tight_layout(w_pad=0.6, h_pad=0.8)
fig.savefig(OUT)
if PNG:
    fig.savefig(PNG, dpi=200)
print("written", OUT)
