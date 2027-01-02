#!/usr/bin/env python3
"""Order and comparison tables of the sin^4 variant (the paper's MMS), from the merged results.

  tables_sin4.py <results_dir>  > tables_sin4.md
"""
import csv
import math
import os
import sys

C = sys.argv[1]
err = list(csv.DictReader(open(os.path.join(C, "errors.csv"))))
CHK = os.path.join(C, "errors_linux_server_check.csv")
# LINUX_SERVER reruns of the final configuration, the baseline of the series run on LINUX_SERVER
err += [dict(r, series=r["series"] + "@LINUX_SERVER") for r in csv.DictReader(open(CHK))] if os.path.exists(CHK) else []
cpl = list(csv.DictReader(open(os.path.join(C, "coupling.csv"))))
td = list(csv.DictReader(open(os.path.join(C, "tdiff.csv"))))
se = list(csv.DictReader(open(os.path.join(C, "sextrap.csv"))))
NS = [16, 32, 64, 128]
Q = ["U", "p", "D", "Us", "intD", "intTrac", "intP"]
QI = ["U", "p"]


def e(s, n, q, dt=None, t="0.4", norm="L2"):
    dt = 0.32 / n if dt is None else dt
    for r in err:
        if r["series"] == s and int(r["n"]) == n and r["time"] == t and abs(float(r["dt"]) - dt) < 1e-12:
            return float(r["%s_%s" % (q, norm)])
    return None


def orders(v):
    return ", ".join("%.2f" % math.log2(a / b) if a and b else "-" for a, b in zip(v[:-1], v[1:]))


def table(title, s, dt=None, norms=(("L2", Q), ("Linf", QI))):
    print("\n#### %s\n\n| quantity | n16 | n32 | n64 | n128 | orders |\n|---|---|---|---|---|---|" % title)
    for norm, qs in norms:
        for q in qs:
            v = [e(s, n, q, dt, norm=norm) for n in NS]
            print("| %s_%s | %s | %s |" % (q, norm, " | ".join("%.3e" % x if x else "-" for x in v), orders(v)))


print("# sin4 variant: tables (t = 0.4)")
for s in ("c-A-sin4", "c-R-sin4", "c-A-sin4-leg6", "c-A-sin4-ddtc", "c-A-sin4-nO1", "c-A-sin4-noFC",
          "c-A-sin4-noSSG"):
    table(s + " combined (dt = 0.32/n)", s)
for s in ("s-A-sin4", "s-R-sin4"):
    table(s + " spatial at dt = 1.25e-3 (not extrapolated)", s, 0.00125)

print("\n### Spatial, temporal error extrapolated out (sextrap)\n")
print("| label | quantity | n16 | n32 | n64 | n128 | orders | dt-halving change on n128 |\n|---|---|---|---|---|---|---|---|")
for lab in ("s-A-sin4", "s-R-sin4"):
    for q in ("U", "p", "D", "Us", "intTrac"):
        rows = sorted((int(r["n"]), r) for r in se if r["label"] == lab and r["quantity"] == q)
        v = [float(r["L2_extrap"]) for _, r in rows]
        r128 = dict(rows).get(128)
        ch = "%+.1f%%" % (100 * (float(r128["L2_dt2"]) / float(r128["L2_dt"]) - 1)) if r128 else "-"
        print("| %s | %s | %s | %s | %s |" % (lab, q, " | ".join("%.3e" % x for x in v), orders(v), ch))

print("\n### Temporal differences on fixed meshes (tdiff)\n")
print("| label | quantity | dt_fine: diff_L2 (order) |\n|---|---|---|")
for lab in sorted({r["label"] for r in td if "sin4" in r["label"]}):
    for q in ("U", "p", "D", "Us", "intTrac"):
        rows = sorted(((float(r["dt_fine"]), r) for r in td if r["label"] == lab and r["quantity"] == q), reverse=True)
        if rows:
            print("| %s | %s | %s |" % (lab, q, "; ".join("%g: %.3e (%s)" % (d, float(r["diff_L2"]), r["order_L2"] or "-")
                                                          for d, r in rows)))

print("\n### Relative change of the combined errors against the final configuration (c-*-sin4, same machine)\n")
print("| series | n | " + " | ".join(Q) + " | U_Linf | p_Linf |\n|---|---|" + "---|" * (len(Q) + 2))
for s in ("c-A-sin4-leg6", "c-R-sin4-leg6", "c-A-sin4-all7", "c-R-sin4-all7", "c-A-sin4-ddtc", "c-A-sin4-nO1",
          "c-A-sin4-noFC", "c-A-sin4-noSSG"):
    base = ("c-A-sin4" if "-A-" in s else "c-R-sin4") + "@LINUX_SERVER"
    for n in NS:
        a = [e(s, n, q) for q in Q] + [e(s, n, q, norm="Linf") for q in QI]
        b = [e(base, n, q) for q in Q] + [e(base, n, q, norm="Linf") for q in QI]
        if a[0] and b[0]:
            print("| %s | %d | %s |" % (s, n, " | ".join("%+.2e" % (x / y - 1) for x, y in zip(a, b))))

print("\n### Level-to-level change of the final configuration, |e(n) - e(2n)| / e(2n)\n")
for base in ("c-A-sin4", "c-R-sin4"):
    for n in (16, 32, 64):
        print("- %s %d->%d: %s" % (base, n, 2 * n, ", ".join("%s %.0f%%" % (q, 100 * abs(e(base, n, q) / e(base, 2 * n, q) - 1))
                                                         for q in Q[:-1])))

print("\n### Final configuration repeated on LINUX_SERVER, relative to Sonic\n")
for base in ("c-A-sin4", "c-R-sin4"):
    for n in NS:
        print("- %s %d: %s" % (base, n, ", ".join("%s %+.1e" % (q, e(base + "@LINUX_SERVER", n, q) / e(base, n, q) - 1) for q in Q)))

print("\n### Coupling statistics\n")
print("| series | n | dt | mean it | max it | at max | max r1 | max r2 | wall s | ranks | machine |\n|---|---|---|---|---|---|---|---|---|---|---|")
for r in sorted(cpl, key=lambda r: (r["series"], int(r["n"]), -float(r["dt"]))):
    if "sin4" in r["series"]:
        print("| " + " | ".join(r.get(k, "") for k in ("series", "n", "dt", "mean_iterations", "max_iterations",
                                                     "steps_at_nOuterCorr", "max_final_residual1",
                                                     "max_final_residual2", "wall_s", "ranks", "machine")) + " |")
