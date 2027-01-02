#!/usr/bin/env python3
"""QoIs of quarter-tube runs with the functions of the verification driver (time scheme and step free). usage: extract_quarter_tube.py <driver root 3dTube> <out dir> <label=case> ..."""
import csv, importlib.util, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
s = importlib.util.spec_from_file_location("d", Path(sys.argv[1])/"verification/scripts/tube_3d_verification.py"); d = importlib.util.module_from_spec(s); s.loader.exec_module(d)
ref = json.loads(d.REFERENCE_FILE.read_text()); end = float(ref["end_time_s"]); O = Path(sys.argv[2]); O.mkdir(parents=True, exist_ok=True); rows = []
for a in sys.argv[3:]:
    n, c = a.split("=", 1); c = Path(c)
    try:
        d.check_solver_log(c, n); r = dict(run=n, delta_t_s=d.case_delta_t(c), cores=d.solver_ranks(c), clock_time_s=d.clock_time(c)); r.update(d.extract(c, ref, end))
        try: r.update(d.coupling_summary(c, "robin", end))
        except Exception as e: print(n, "coupling summary:", e)
        d.published_checks([r], ref, "literature"); d.history_differences(r, ref, "literature"); h = r.pop("_histories")
        with open(O/f"{n}_pointA.csv", "w") as f:
            f.write("time_s,ur_A_m,uz_A_m\n"); [f.write(f"{t:.9e},{x:.9e},{y:.9e}\n") for (t, x), (_, y) in zip(h["radial_A"], h["axial_A"])]
        rows.append(r)
    except Exception as e: print("FAILED", n, repr(e))
K = []; [K.append(k) for r in rows for k in r if k not in K]
with open(O/"tube_qoi.csv", "w", newline="") as f: w = csv.DictWriter(f, K); w.writeheader(); w.writerows(rows)
for r in rows: print(r["run"], {k: r[k] for k in ("delta_t_s", "ur_max_A_m", "t_ur_max_A_s", "uz_min_A_m", "ur_min_late_A_m", "t_arrival_A_s", "wave_speed_pressure_m_s") if k in r})
