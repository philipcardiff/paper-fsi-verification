"""FSI1 (cubic solid): effect of the pseudo-time step, and IQN-ILS against Robin-Neumann.

Usage: python3 fsi1_checks.py > fsi1_checks.txt

half1, half2: levels 1x and 2x from rest to t = 30 s with half the time step
of the reported runs (../fsi1_cubic/results_levels.csv); final values.
iqn1, rn1: level 1x continued from the same t = 30 s state for 1 s at
0.001 s; means over the last 0.5 s. Forces are per 0.015 m depth, and only
ratios are formed from them.
"""
import csv
from pathlib import Path

H = Path(__file__).resolve().parent
NAMES = ("ux", "uy", "drag", "lift")
DEPTH = 0.015


def history(name):
    with open(H/"histories"/(name + ".csv")) as f:
        rows = [[float(v) for v in r] for r in list(csv.reader(f))[1:]]
    return [[r[0], r[1], r[2], r[3]/DEPTH, r[4]/DEPTH] for r in rows]


reported = {}
with open(H.parent/"fsi1_cubic"/"results_levels.csv") as f:
    for r in csv.DictReader(f):
        reported[r["level"], r["qoi"]] = r["new"]

print("Pseudo-time step halved to 0.0125 s, change of the final value (%)")
for level, name in (("1x", "half1"), ("2x", "half2")):
    end = history(name)[-1]
    print(level, "t = %g s" % end[0], *("%s %+.4f" % (
        q, 100*(end[i+1]/float(reported[level, q]) - 1))
        for i, q in enumerate(NAMES)))

print("Robin-Neumann against IQN-ILS, 1x, relative difference")
a, b = history("iqn1"), history("rn1")
half = [(x, y) for x, y in zip(a, b) if x[0] > 30.5 + 1e-9]
assert all(x[0] == y[0] for x, y in half)
for i, q in enumerate(NAMES):
    ma = sum(x[i+1] for x, _ in half)/len(half)
    mb = sum(y[i+1] for _, y in half)/len(half)
    d = max(abs(y[i+1] - x[i+1]) for x, y in half)/abs(ma)
    print("%-4s means over last 0.5 s %.1e, largest at one time %.1e"
          % (q, abs(mb/ma - 1), d))
with open(H/"robin_last_iteration.csv") as f:
    s = list(csv.DictReader(f))
bad = [float(r["pressure_residual"]) for r in s if r["state"] != "1"]
print("Robin steps", len(s), "with a criterion not met", len(bad),
      "largest pressure residual %.1e" % max(bad), "mean iterations %.1f"
      % (sum(int(r["iterations"]) for r in s)/len(s)))
