#!/usr/bin/env python3
"""Run tdiff.py on every fixed-mesh time-step sequence of the study (Sonic).

  tdiff_all.py [out.csv]     (sequences with a missing run are truncated at the first gap)
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("MMS_ROOT", ".")  # directory that holds runs/
R = os.path.join(ROOT, "runs")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "collected", "tdiff.csv")
if os.path.exists(out):
    os.remove(out)
DT = [0.04, 0.02, 0.01, 0.005, 0.0025, 0.00125]


def seq(label, n, src, exact="evalExact"):
    """src: dict dt -> series directory name."""
    runs = []
    for dt in DT:
        if dt not in src:
            continue
        d = os.path.join(R, src[dt], "n%d_dt%g" % (n, dt))
        if not os.path.exists(os.path.join(d, "DONE")):
            if not runs:
                continue
            print(label, "missing", d)
            break
        runs.append(d)
    if len(runs) >= 3:
        subprocess.run([sys.executable, os.path.join(HERE, "tdiff.py"), out, label] + runs +
                       ["--exact", exact], check=True)


def m(t, comb, s=None, n=64):
    """t-series for the large steps, comb series at dt = 0.32/n, s-series at 0.00125."""
    d = {dt: t for dt in DT}
    d[0.32 / n] = comb
    if s:
        d[0.00125] = s
    return d


for n in (64, 128):
    seq("A-n%d" % n, n, m("t-A", "c-A-all6" if n == 128 else "t-A", "s-A", n))
    seq("R-n%d" % n, n, m("t-R", "c-R-all6" if n == 128 else "t-R", "s-R", n))
    seq("A-ns-n%d" % n, n, m("t-A-ns", "c-A-ns" if n == 128 else "t-A-ns", None, n))
    seq("A-sin4-n%d" % n, n, m("t-A-sin4", "c-A-sin4" if n == 128 else "t-A-sin4", None, n), "evalExactSin4")
    seq("A-ddtc-n%d" % n, n, m("t-A-ddtc", "c-A-ddtc" if n == 128 else "t-A-ddtc", None, n))
seq("A-nO1-n64", 64, m("t-A-nO1", "t-A-nO1", None, 64))
# second batch (8 Dec): sin4 with Robin-Neumann, and sin4 with ddtCorr on (n = 128)
seq("R-sin4-n128", 128, m("t-R-sin4", "c-R-sin4", "s-R-sin4", 128), "evalExactSin4")
seq("A-sin4-ddtc-n128", 128, m("t-A-sin4-ddtc", "c-A-sin4-ddtc", None, 128), "evalExactSin4")
print("done", out)
