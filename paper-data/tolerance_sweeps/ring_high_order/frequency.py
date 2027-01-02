#!/usr/bin/env python3
"""Ring tolerance sweep: frequency, wet/dry ratio error and iterations from histories/, with the functions of the verification driver.
usage: FSI_ARCHIVE=<data archive> frequency.py   (writes ring_tolerance.csv)"""
import csv, importlib.util, json, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; A = Path(os.environ["FSI_ARCHIVE"])/"cases/ring"
s = importlib.util.spec_from_file_location("d", A/"_driver/verification/scripts/ring_added_mass_verification.py"); d = importlib.util.module_from_spec(s); s.loader.exec_module(d)
exact = json.loads(d.REFERENCE_FILE.read_text())["exact"]["levels"]["strong"]
dry = next(float(r["omega"]) for r in csv.DictReader(open(HERE.parents[1]/"ring_added_mass_final/ringAddedMass_results.csv")) if r["name"] == "dry_highOrder_m2_n100_p4")
rows = []
for c in ("iqn", "rn"):
    for k in range(4, 9):
        h = list(csv.DictReader(open(HERE/f"histories/{c}_1e-{k}.csv"))); n = [int(r["iterations_after_first"]) for r in h]
        r = d.frequency_and_damping([float(q["time_s"]) for q in h], [0.5*(float(q["ux_pointX_m"])-float(q["uy_pointY_m"])) for q in h], 4)
        rows.append(dict(coupling=c, tol=f"1e-{k}", omega=r["omega"], omega_dry=dry, error_pct=100*(r["omega"]/exact["omega"]-1), ratio_error_pct=100*(r["omega"]/dry/exact["ratio"]-1),
                         loss_per_period=r["loss_per_period"], mean_iterations=sum(n)/len(n), max_iterations=max(n)))
with open(HERE/"ring_tolerance.csv", "w", newline="") as f: w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n"); w.writeheader(); w.writerows(rows)
for r in rows: print(r["coupling"], r["tol"], "ratio error %.5f %%, iterations %.1f / %d" % (r["ratio_error_pct"], r["mean_iterations"], r["max_iterations"]))
