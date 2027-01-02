#!/usr/bin/env python3
"""Merge the collected results of the two machines of the study.

  merge_results.py <sonic_collected> <linux_server_collected> <out_dir>

Rows of the Sonic files are kept; rows of the LINUX_SERVER files are added for every
series (errors, coupling, sextrap) or label (tdiff) that Sonic does not have. A column
'machine' is appended. The LINUX_SERVER reruns of series that Sonic has (c-A-sin4, c-R-sin4)
are kept as a separate check in errors_linux_server_check.csv.
"""
import csv
import os
import sys

son, xen, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
KEY = {"errors.csv": "series", "coupling.csv": "series", "sextrap.csv": "label", "tdiff.csv": "label",
       "fdiff.csv": "label"}
for f, k in KEY.items():
    rows_s = list(csv.DictReader(open(os.path.join(son, f)))) if os.path.exists(os.path.join(son, f)) else []
    rows_x = list(csv.DictReader(open(os.path.join(xen, f)))) if os.path.exists(os.path.join(xen, f)) else []
    have = {r[k] for r in rows_s}
    fields = list((rows_s or rows_x)[0].keys()) + ["machine"]
    with open(os.path.join(out, f), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows_s:
            w.writerow(dict(r, machine="sonic"))
        for r in rows_x:
            if r[k] not in have:
                w.writerow(dict(r, machine="LINUX_SERVER"))
    if f == "errors.csv":
        chk = [r for r in rows_x if r[k] in have]
        if chk:
            with open(os.path.join(out, "errors_linux_server_check.csv"), "w", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(chk[0].keys()))
                w.writeheader()
                w.writerows(chk)
    print(f, len(rows_s), "+", sum(1 for r in rows_x if r[k] not in have))
