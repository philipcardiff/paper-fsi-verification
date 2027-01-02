#!/usr/bin/env python3
"""Convergence figure of the manufactured FSI solution (sin^4 time factor, normal start-up).

  figure_sin4.py <results_dir> <out.pdf> [--png preview.png]

Full text width (427 pt), paper style (paper-data/figstyle). Panels:
 (a) space: L2 errors at t = 0.4 with the temporal error extrapolated out
     (dt = 1.25e-3 and 6.25e-4); Aitken filled, Robin-Neumann open;
 (b) time: differences of successive dt solutions on n = 128, in which the spatial
     error cancels; Aitken filled, Robin-Neumann open, Aitken with ddtCorr on crosses;
 (c) settings: combined refinement (dt = 0.32/n), ratio of the L2 error with one setting
     changed to that of the final configuration (Aitken).
Reads errors.csv, tdiff.csv and sextrap.csv of the study.
"""
import csv
import os
import sys
from pathlib import Path

here = Path(__file__).resolve()
for p in [here.parents[i] / "figstyle" for i in range(1, 5)]:
    if p.exists():
        sys.path.insert(0, str(p))
        break
import figstyle  # noqa: E402

figstyle.use()
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import LogLocator, NullFormatter  # noqa: E402

C, OUT = sys.argv[1], sys.argv[2]
PNG = sys.argv[sys.argv.index("--png") + 1] if "--png" in sys.argv else None
err = list(csv.DictReader(open(os.path.join(C, "errors.csv"))))
# the settings series ran on LINUX_SERVER; compare them with the LINUX_SERVER rerun of the final configuration
CHK = os.path.join(C, "errors_linux_server_check.csv")
chk = [dict(r, series=r["series"] + "@LINUX_SERVER") for r in csv.DictReader(open(CHK))] if os.path.exists(CHK) else []
err += chk
td = list(csv.DictReader(open(os.path.join(C, "tdiff.csv"))))
se = list(csv.DictReader(open(os.path.join(C, "sextrap.csv"))))
col = figstyle.OKABE_ITO
NS = [16, 32, 64, 128]
QLAB = {"U": r"$\mathbf{v}_F$", "p": r"$p_F$", "D": r"$\mathbf{D}_S$", "Us": r"$\dot{\mathbf{D}}_S$",
        "intTrac": r"$\mathbf{t}^\Gamma$"}
QCOL = {"U": col[0], "p": col[1], "D": col[2], "Us": col[3], "intTrac": col[4]}
QS = ("U", "p", "D", "Us", "intTrac")


def e(series, n, q, t="0.4"):
    dt = 0.32 / n
    for r in err:
        if r["series"] == series and int(r["n"]) == n and r["time"] == t and abs(float(r["dt"]) - dt) < 1e-12:
            return float(r[q + "_L2"])
    return None


def slope(ax, x0, y0, p, w=2.0):
    x1, y1 = x0 * w, y0 * w ** p
    ax.plot([x0, x1, x1, x0], [y0, y1, y0, y0], color="0.4", lw=0.6)
    ax.text(x1 * 1.06, (y0 * y1) ** 0.5, str(p), fontsize=6, color="0.3", va="center")


fig, ax = plt.subplots(1, 3, figsize=(figstyle.TEXTWIDTH, 0.40 * figstyle.TEXTWIDTH))

# (a) space
a = ax[0]
for lab, ls, filled in (("s-R-sin4", "--", False), ("s-A-sin4", "-", True)):
    for q in QS:
        pts = sorted((int(r["n"]), float(r["L2_extrap"])) for r in se if r["label"] == lab and r["quantity"] == q)
        if pts:
            a.plot([2.0 / n for n, _ in pts], [v for _, v in pts], ls=ls, marker="o" if filled else "s",
                   ms=2.6 if filled else 4.2, color=QCOL[q],
                   mfc=QCOL[q] if filled else "white", label=QLAB[q] if filled else None)
slope(a, 2.0 / 128, 1.2e-5, 2)
a.set(xscale="log", yscale="log", xlabel="$h$", ylabel="L2 error", title=r"(a) space ($\Delta t\to 0$)")
a.legend(loc="lower right", ncol=2, handlelength=1.4, columnspacing=0.7, fontsize=6)

# (b) time on n = 128
b = ax[1]
for lab, ls, mk, mfc in (("R-sin4-n128", "--", "s", "white"), ("A-sin4-n128", "-", "o", None),
                         ("A-sin4-ddtc-n128", ":", "x", None)):
    for q in QS:
        if lab.endswith("ddtc-n128") and q not in ("U", "p"):
            continue
        pts = sorted((float(r["dt_fine"]), float(r["diff_L2"])) for r in td if r["label"] == lab and r["quantity"] == q)
        if pts:
            b.plot([x for x, _ in pts], [v for _, v in pts], ls=ls, marker=mk, ms=4.2 if mk == "s" else 2.6, color=QCOL[q],
                   mfc=mfc or QCOL[q])
slope(b, 1.6e-3, 6e-6, 2)
b.set(xscale="log", yscale="log", xlabel=r"$\Delta t$", ylabel=r"$\|e_{\Delta t}-e_{\Delta t/2}\|_2$",
      title=r"(b) time, $n = 128$")
b.legend(handles=[Line2D([], [], color="0.3", ls="-", marker="o", ms=2.6, label="Aitken"),
                  Line2D([], [], color="0.3", ls="--", marker="s", mfc="white", ms=4.2, label="Robin--Neumann"),
                  Line2D([], [], color="0.3", ls=":", marker="x", ms=3, label="Aitken, ddtCorr on")],
         loc="upper left", fontsize=6, handlelength=1.8)

# (c) settings: ratio to the final configuration
c = ax[2]
SET = (("c-A-sin4-noFC", "no flux-consistent outlet", "p", "v"),
       ("c-A-sin4-noSSG", "no surface-gradient area", "Us", "^"),
       ("c-A-sin4-nO1", "one outer corrector", "U", "s"),
       ("c-A-sin4-ddtc", "ddtCorr on", "U", "x"),
       ("c-A-sin4-ddtc", None, "p", "x"),
       ("c-A-sin4-leg6", "either-measure test", "intTrac", "D"))
for s, name, q, mk in SET:
    base = "c-A-sin4@LINUX_SERVER" if chk else "c-A-sin4"
    ys = [(n, e(s, n, q), e(base, n, q)) for n in NS]
    ys = [(n, x / y) for n, x, y in ys if x and y]
    if ys:
        c.plot([n for n, _ in ys], [r for _, r in ys], marker=mk, ms=3, color=QCOL[q],
               mfc="white" if mk not in ("x",) else QCOL[q],
               label=("%s (%s)" % (name, QLAB[q])) if name else ("ddtCorr on (%s)" % QLAB[q]))
c.axhline(1.0, color="0.5", lw=0.6)
c.set_ylim(0.3, 20)
c.set(xscale="log", yscale="log", xlabel=r"$n$ ($\Delta t = 0.32/n$)", ylabel="error / error of final set-up",
      title="(c) solver settings, Aitken")
c.legend(loc="upper left", fontsize=5.3, handlelength=1.4)

for x in ax:
    for axis in (x.xaxis, x.yaxis):
        axis.set_minor_formatter(NullFormatter())
    if x is not c:
        x.yaxis.set_major_locator(LogLocator(base=10, numticks=12))
c.set_xticks(NS, [str(n) for n in NS])
c.set_yticks([0.5, 1, 2, 5], ["0.5", "1", "2", "5"])
c.xaxis.set_minor_locator(LogLocator(base=10, subs=(), numticks=1))
fig.tight_layout(w_pad=0.5)
fig.savefig(OUT)
if PNG:
    fig.savefig(PNG, dpi=200)
print("written", OUT)
