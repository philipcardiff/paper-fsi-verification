"""Compare the outer-iteration variants with the recorded 30-iteration runs.
Usage: SOLIDS4FOAM_ROOT=<source tree> MEMBERS=<dir written by run_member.sh> python3 compare.py OUT_DIR
(the recorded runs are not archived: set RECORDED to their directory, or they are skipped)
Writes OUT_DIR/summary.csv, OUT_DIR/differences.csv and copies histories."""
import csv, importlib.util, math, os, shutil, sys
from pathlib import Path
DRV = Path(os.environ["SOLIDS4FOAM_ROOT"]) / ("tutorials/fluidSolidInteraction/"
           "mokLidDrivenCavity/verification/scripts/mok_lid_driven_cavity_verification.py")
spec = importlib.util.spec_from_file_location("mokv", DRV); m = importlib.util.module_from_spec(spec)
sys.modules["mokv"] = m; spec.loader.exec_module(m)
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
REC = Path(os.environ.get("RECORDED", "recorded"))
NEW = Path(os.environ.get("MEMBERS", "members"))
MEMBERS = [("mesh", "mesh64", 0.05), ("mesh", "mesh96", 0.025), ("timestep", "dt0.1", 0.1)]
VARIANTS = ["recorded", "base30", "it100", "tight100"]
W0, W1, P = 20.0, 70.0, 5.0

def run_dir(variant, study, name):
    if variant == "recorded":
        return REC / f"{study}_{name}" / "mokLidDrivenCavity/verification/work" / study / name
    return NEW / f"{variant}_{study}_{name}" / "mokLidDrivenCavity/verification/work" / study / name

def force_y(d):
    rows = m.numeric_rows(d / "postProcessing/fluid/forces/0/force.dat")
    return [(r[0], r[2]) for r in rows if len(r) >= 3]

def outer_stats(variant, study, name, d, dt):
    if variant == "recorded":
        f = REC / f"{name}_outer.csv"
    else:
        f = NEW / f"{variant}_{study}_{name}" / "outer_iterations.csv"
    if not f.is_file():
        return {}
    rows = list(csv.DictReader(open(f)))
    fv = open(d / "system/fluid/fvSolution").read() if (d / "system/fluid/fvSolution").exists() else ""
    tolU, tolp = (1e-7, 1e-5) if variant == "tight100" else (1e-6, 1e-4)
    nmax = 100 if variant in ("it100", "tight100") else 30
    last_met = sum(int(r["last_met"]) for r in rows)
    last_res_met = sum(float(r["last_U_checked"]) < tolU and float(r["last_p_checked"]) < tolp for r in rows)
    solves = sum(int(r["fluid_solves"]) for r in rows)
    unc = sum(int(r["fluid_solves_unconverged"]) for r in rows)
    lastouter = [int(r["last_outer"]) for r in rows]
    unmet = [r for r in rows if not int(r["last_met"])]
    return {
        "steps": len(rows), "fluid_solves": solves, "fluid_solves_at_limit": unc,
        "steps_last_solve_at_limit": len(rows) - last_met,
        "steps_last_solve_residuals_met": last_res_met,
        "last_outer_mean": sum(lastouter) / len(lastouter), "last_outer_max": max(lastouter),
        "max_outer_any": max(int(r["max_outer"]) for r in rows),
        "max_U_checked_last": max(float(r["last_U_checked"]) for r in rows),
        "max_p_checked_last": max(float(r["last_p_checked"]) for r in rows),
        "max_U_checked_unconverged_any": max(float(r["max_U_checked_unconverged"]) for r in rows),
        "max_p_checked_unconverged_any": max(float(r["max_p_checked_unconverged"]) for r in rows),
        "tol_U": tolU, "tol_p": tolp, "n_outer_limit": nmax,
    }

summary, diffs = [], []
for study, name, dt in MEMBERS:
    data = {}
    for v in VARIANTS:
        d = run_dir(v, study, name)
        if not (d / "log.solids4Foam").exists():
            continue
        try:
            h = m.read_history(d); fy = force_y(d)
        except Exception as e:
            print(v, name, "skip:", e); continue
        complete = h[-1][0] >= W1 - 0.5 * dt
        its = m.read_iterations(d)
        row = {"member": name, "variant": v, "dt": dt, "complete": complete, "t_end": h[-1][0],
               "coupling_its_mean": sum(its) / len(its) if its else math.nan,
               "coupling_its_max": max(its) if its else 0}
        if complete:
            s = m.periodic_stats(h, W0, W1, P); sf = m.periodic_stats(fy, W0, W1, P)
            row.update({"peak": s["peak"], "trough": s["trough"], "mean": s["mean"],
                        "Fy_peak": sf["peak"], "Fy_trough": sf["trough"], "Fy_mean": sf["mean"]})
        row.update(outer_stats(v, study, name, d, dt))
        summary.append(row)
        data[v] = (h, fy, row)
        hd = out / "histories"; hd.mkdir(exist_ok=True)
        with open(hd / f"{v}-{name}.csv", "w") as f:
            f.write("# time (s), midpoint u_y (m), interface F_y (N)\n")
            fyd = dict(fy)
            for t, u in h:
                f.write(f"{t:g},{u:.8e},{fyd.get(t, float('nan')):.8e}\n")
    for base in ("recorded", "base30"):
        if base not in data:
            continue
        hb, fb, rb = data[base]
        for v in ("base30", "it100", "tight100"):
            if v == base or v not in data:
                continue
            h, fy, r = data[v]
            end = min(h[-1][0], hb[-1][0])
            row = {"member": name, "variant": v, "against": base, "t_common_end": end}
            pk = rb.get("peak")
            for q in ("peak", "trough", "mean", "Fy_peak", "Fy_trough", "Fy_mean"):
                if q in r and q in rb:
                    row[f"d_{q}_pct"] = 100 * (r[q] - rb[q]) / abs(rb[q])
            hdif = m.history_difference(h, hb, W0, end) if end > W0 else math.nan
            hdif_all = m.history_difference(h, hb, 0.0, end)
            fdif = m.history_difference(fy, fb, W0, end) if end > W0 else math.nan
            fpk = max(abs(x) for t, x in fb if t >= W0) if end > W0 else math.nan
            row.update({"max_dUy_20_70_m": hdif, "max_dUy_0_70_m": hdif_all,
                        "max_dUy_20_70_pct_peak": 100 * hdif / pk if pk else math.nan,
                        "max_dFy_20_70_N": fdif, "max_dFy_20_70_pct_maxFy": 100 * fdif / fpk if fpk else math.nan})
            diffs.append(row)

def write(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys: keys.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
write(out / "summary.csv", summary); write(out / "differences.csv", diffs)
for r in summary: print(r)
for r in diffs: print(r)
