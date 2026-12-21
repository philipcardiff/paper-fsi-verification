# Turek–Hron FSI2, Gmsh level 1: coupling-tolerance, time-step and end-time checks

These runs supply the evidence for the "Time step and coupling" and "Periodicity and window"
paragraphs of Section 5.3.1 (`sec:fsi2`). Each is a fresh copy of the L1 production case
(`../README.md`; Sonic `$SCRATCH/fsi2gmsh/cases/g1_np24`, job 1191707) with one setting
changed. Mesh, decomposition, `0/`, `constant/` and `system/` are otherwise identical
(`settings_diff.txt`).

## Runs (UCD Sonic, 24 ranks, Xeon Gold 6542Y, one node per job)

| Run | Change from the baseline | Job(s) | Wall time |
|---|---|---|---|
| baseline `g1` | – (IQN-ILS, all-measure test, `outerCorrTolerance 1e-6`, `nOuterCorr 50`, `couplingReuse 5`, Δt = 4e-4 s, to t = 12 s) | 1191707 | 9.3 h |
| `g1_tol1e-7` | `outerCorrTolerance 1e-7`, `nOuterCorr 100` | 1240151 (t = 0–11.7148 s, aborted), 1256477 (restart from the t = 11.5 s checkpoint to 12 s) | 14.3 h + 1.0 h |
| `g1_dthalf` | Δt = 2e-4 s (`writeInterval 1250`, keeps the 0.25 s checkpoints) | 1240152, t = 0–12 s | 17.1 h |
| `g1_long16` | `endTime 16` | 1240153, t = 0–16 s | 14.2 h |

- **Build:** solids4foam `9e6d1bfb2` (`9e6d1bfb270345d08dfac2a2ecc65ae84e4b0a25` in every
  `runs/*/run_provenance.txt`), binaries of 17 Nov 2026 in `$SCRATCH/OpenFOAM/gmshpart-v2512`
  (OpenFOAM v2512, `linux64GccDPInt32Opt`, GCC 11.5 `-O3`): the build and environment of the baseline.
  Job script `sonic_run.slurm`: a copy of the baseline script, kept as run. It restarts from the
  latest checkpoint. It does not propagate the solver exit status, since it ends with `echo`/`date`,
  so Slurm reports COMPLETED even when the solver fails; check `run exit=` in the Slurm output. It
  also does not archive `fsiResiduals.dat` before a restart, so that was done by hand (below).
- **Output:** the function objects write every step in every run (every 2e-4 s for `g1_dthalf`).
  The analysis is time-based, so the outputs are comparable.
- **`g1_long16` is a fresh run from t = 0, not a restart of the baseline.** A restart from the
  baseline's t = 12 s checkpoint would start IQN-ILS without its `couplingReuse` history. The fresh run
  is bit-identical to the baseline for t ≤ 12 s: displacement, both force files and every
  coupling-iteration row of `fsiResiduals.dat` (`repeatability_check.py`, `repeatability_check.txt`).
  The runs are therefore deterministic on this node type, rank count and build.
- **`g1_tol1e-7` restart** (`runs/g1_tol1e-7/sensitivity.txt`): the first job aborted at
  t = 11.7148 s, in coupling iteration 13.
  - The fluid `Ux` solve (PBiCG/DILU, absolute tolerance 1e-9) diverged from an initial residual of
    7.3e-7 to 7.2e75 in 1000 iterations, followed by a floating-point exception. Slurm reports
    COMPLETED, but the solver exit code is 59.
  - The baseline and `g1_long16` logs have one 1000-iteration `Ux` solve at the same log line. It
    stagnated at 1.1e-8 and did not diverge.
  - The runs are deterministic, so a rerun from t = 0 would repeat the breakdown. The case was
    therefore restarted, with unchanged settings, from its t = 11.5 s checkpoint (binary, full
    precision).
  - Over the 536 common steps (11.5–11.7144 s) the restarted segment differs from the first run by
    at most 8.8e-9 m in u_y and 0.011 N/m in lift. Over the same steps the tolerances 1e-6 and 1e-7
    differ by up to 4.5e-5 m and 0.24 N/m (`restart_overlap.py`, `restart_overlap.csv`).
  - The merged record follows the rule of `ht_coupled_analysis.py`: the first run's
    `fsiResiduals.dat` is kept as `fsiResiduals.dat.upto_11.7148`, and the restarted segment's
    postProcessing directories (`11.5/`) override the first run's for t > 11.5 s.
- **`g1_dthalf` start-up:** unlike the FSI3 halved-step run, the first coupled step passed without
  intervention (ramped inflow). No solid SNES failure occurred.
- Case data: Sonic `$SCRATCH/fsi2gmsh_l1sens/cases/`. The first-run log and postProcessing
  of `g1_tol1e-7` are in its `run1_backup/`. PostProcessing and reduced logs are on the Mac in
  `~/claude-runs/fsi2gmsh/results/l1sens/`.

## Audit (`audit.csv`)

All jobs are single-node, 24 ranks and `startFrom startTime`, except the `g1_tol1e-7` restart, which
uses `latestTime` from 11.5.
- **PETSc:** no `DIVERGED` and no FATAL in any run, apart from the fluid-solver abort above.
  Every solid and mesh-motion SNES solve converged.
- **Coupling, `g1_tol1e-7`:** every one of the 25 000 coupled steps was accepted below 1e-7. The
  maximum was 85 iterations, so none reached 100, and 3 steps exceeded 50.
- **Coupling, `g1_dthalf`:** one step (t = 9.904 s, in the window) reached the limit of 50 and was
  accepted at 1.42e-6.
- **Coupling, `g1_long16`:** every step converged below 1e-6, with a maximum of 38 iterations.
- **Courant number (maximum):** 4.40 (`g1_tol1e-7`, `g1_long16`) and 2.20 (`g1_dthalf`).

## Analysis

```bash
S=../scripts
python3 $S/ht_coupled_analysis.py --case g1=g1_np24 --case g1_dthalf=g1_dthalf \
    --t-end 12 --periods 5 --drift-from 8 --n-outer 50 --json a.json --csv a.csv
python3 $S/ht_coupled_analysis.py --case g1_tol1e-7=g1_tol1e-7 \
    --t-end 12 --periods 5 --drift-from 8 --n-outer 100 --json b.json --csv b.csv
# g1_sens.csv/json = rows g1, g1_tol1e-7, g1_dthalf of a and b (same header)
python3 $S/ht_coupled_analysis.py --case g1_long16=g1_long16 --t-end 16 --periods 5 \
    --drift-from 12 --json long16_t16.json --csv long16_t16.csv
python3 compute_changes.py g1_sens.csv long16_t16.csv ../window_12s/g123.csv > changes.csv
python3 coupling_extremes.py g1_baseline=g1_long16:50:1e-6 g1_tol1e-7=g1_tol1e-7:100:1e-7 \
    g1_dthalf=g1_dthalf:50:1e-6 > coupling.csv
python3 $S/per_period.py g1_long16=g1_long16 g1_tol1e-7=g1_tol1e-7 g1_dthalf=g1_dthalf > per_period.csv
python3 restart_overlap.py g1_tol1e-7 g1_long16 > restart_overlap.csv
python3 repeatability_check.py g1_long16 g1_np24 > repeatability_check.txt
```

- The baseline row of `g1_sens.csv` equals the L1 row of `../window_12s/g123.csv` exactly
  (`compute_changes.py` checks this).
- QoIs are as in `../README.md`: the last five full u_y periods before t = 12 s, or before 16 s for
  `long16_t16.csv`.
- The baseline coupling statistics in `coupling.csv` are taken from `g1_long16`, which is
  identical to the baseline to t = 12 s.

| File | Content |
|---|---|
| `g1_sens.csv`, `g1_sens.json` | `ht_coupled_analysis.py` on the baseline, `g1_tol1e-7` and `g1_dthalf` (m, N/m, Hz), window before 12 s. |
| `long16_t16.csv`, `long16_t16.json` | The same on `g1_long16`, window before 16 s (13.165–15.749 s), with the sliding windows. |
| `changes.csv` | QoIs and relative changes from the baseline, next to the L1→L2 and L2→L3 changes; the last column is the ratio of the Δt change to the L2→L3 change. |
| `coupling.csv` | Coupling iterations per step by phase (`coupled_to_12` is the common interval; `coupled_to_end` includes 12–16 s of `g1_long16`) and by stroke position (\|u_y − mean\|/amplitude over 7.5–12 s), steps at the limit, residual at acceptance. |
| `per_period.csv` | Per-period mean and amplitude of u_y, u_x, drag and lift from t = 5 s to the end of each run. |
| `audit.csv` | Jobs, nodes, wall times, segments, SNES outcomes, limit hits, 1000-iteration linear solves, Courant maximum. |
| `restart_overlap.*`, `repeatability_check.*` | The restart and repeatability checks above. |
| `settings_diff.txt` | `diff -r` of each case against the baseline (`startFrom` is set by the job script). |
| `runs/` | `run_provenance.txt`, `sensitivity.txt` and Slurm output of each job. |

## Results (`changes.csv`; changes relative to the baseline L1, window before t = 12 s)

| QoI | baseline L1 | tol 1e-7 | Δt/2 | to 16 s (window before 16 s) | L1→L2 | L2→L3 |
|---|---|---|---|---|---|---|
| u_x (max+min)/2 (mm) | −15.188 | +0.005 % | +0.010 % | −0.006 % | −0.18 % | −0.07 % |
| u_x amplitude (mm) | 12.979 | −0.004 % | −0.027 % | −0.050 % | +0.15 % | +0.02 % |
| u_y (max+min)/2 (mm) | 1.281 | −0.003 % | +0.075 % | −0.32 % | +0.54 % | −3.7 % |
| u_y amplitude (mm) | 82.618 | −0.003 % | −0.003 % | +0.001 % | +0.04 % | +0.07 % |
| frequency (Hz) | 1.9356 | +0.000 % | −0.001 % | −0.004 % | −0.19 % | −0.07 % |
| drag (max+min)/2 (N/m) | 218.09 | −0.002 % | +0.014 % | +0.047 % | −0.20 % | −0.05 % |
| drag amplitude (N/m) | 80.76 | −0.008 % | +0.030 % | +0.043 % | −0.54 % | −0.26 % |
| lift amplitude (N/m) | 244.33 | −0.012 % | +0.073 % | +0.37 % | −0.61 % | −0.10 % |
| lift amplitude, 4 ms average | 244.14 | −0.006 % | +0.069 % | +0.37 % | −0.61 % | −0.21 % |

### Coupling tolerance

- Every QoI changes by at most 0.012 % (lift amplitude), an eighth of its L2→L3 change. For the
  drag amplitude and the u_x mean the change is 1/30 and 1/15 of the L2→L3 change.
- The tip histories differ by at most 4.6e-5 m (u_y) and 1.7e-5 m (u_x) over t = 2–12 s.

### IQN-ILS iterations

| Phase or stroke position | Baseline (1e-6) | Tol 1e-7 |
|---|---|---|
| All coupled steps (2–12 s) | 4.25 | 6.84 |
| Saturated phase (7.5–12 s) | 4.90 | 8.60 |
| Near the extremes, \|u_y − mean\| > 0.8 amplitude | 5.9 (maximum 38) | 11.7 (maximum 85) |
| Within 0.95 of the amplitude | 6.5 | 14.0 |
| Near the mean, < 0.2 amplitude | 4.0 | 6.2 |

- The extra iterations concentrate at the extremes of the motion, where the L3 limit hits occur.
- Residual at acceptance (median r1): 5.5e-8 at 1e-7, against 6.3e-7 at 1e-6.

### Time step

- The lift amplitude rises by +0.073 % and the drag amplitude by +0.030 %. The u_x amplitude falls
  by −0.027 %.
- The other QoIs change by at most 0.014 %, except the near-zero u_y mean (+0.075 %).
- Per period, the lift amplitude is 0.06–0.10 % higher in every period from 7.5 s, in the same phase
  (start of period within about 0.5 ms). Halving Δt therefore shifts the response and leaves the
  modulation unchanged.
- Δt falls by √2 per level, so the temporal part of a level-to-level change is smaller than the
  change on halving Δt, for any order.
- Ratio of the Δt change to the L2→L3 change:

  | QoI | Ratio | Sign |
  |---|---|---|
  | u_x mean | 0.13 | |
  | drag amplitude | 0.11 | |
  | frequency | 0.01 | |
  | drag mean | 0.27 | |
  | lift amplitude | 0.73 | opposite |
  | lift amplitude, 4 ms average | 0.33 | opposite |
  | u_x amplitude | 1.4 | opposite |

- The L2→L3 changes of the lift and u_x amplitudes are therefore of the size of the temporal error.

### End time (periodicity)

- The per-period lift amplitude goes 254.9 (period from 7.48 s), 255.3, 248.4, 243.4, 242.7, 244.2,
  245.5, 245.9 N/m (11.10 s). It then stays within 245.1–245.6 N/m from 11.6 s, and within
  245.08–245.28 N/m from 12.6 s to 16 s.
- Over the five periods before 16 s, the per-period values vary by 0.075 % (lift amplitude),
  0.026 % (drag amplitude) and ≤ 0.011 % for the other QoIs, except the near-zero u_y mean
  (0.04 %). Over the five periods before 12 s they vary by 1.3 %, 0.9 % and ≤ 0.3 %, with the
  u_y mean at 2.2 %. The modulation has decayed by 16 s.
- Moving the window from before 12 s to before 16 s changes the lift amplitude by +0.37 % and the
  u_y mean by −0.32 %. The other QoIs change by ≤ 0.05 %.
- The window before 12 s thus places the L1 lift amplitude 0.4 % below its settled value. This is
  more than its L2→L3 change, although the L2→L3 change itself moves by ≤ 0.08 percentage points
  with the window (`../window_12s/window_sensitivity.csv`).

## Use in the paper

The paper takes the FSI2 QoIs over the five periods before t = 16 s on all three levels
(`../README.md`, L2 and L3 continued to 16 s in `../extension_16s/`). These L1 checks, made over
the window before 12 s, estimate the temporal and iterative parts of the L2-to-L3 changes: the
Δt and tolerance changes of the u_x mean and the drag amplitude are at most a seventh of their
L2-to-L3 changes over the window before 16 s, which supports their conditional Richardson values.
