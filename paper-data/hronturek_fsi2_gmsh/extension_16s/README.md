# FSI2 Gmsh family: continuation of L2 and L3 to t = 16 s

The paper's FSI2 QoIs are taken over the last five full periods before t = 16 s, where the slow
modulation of the per-period amplitudes after saturation has decayed (`../README.md`). L1 was run
from t = 0 to 16 s (`../sensitivity_L1/`, job 1240153). L2 and L3 were continued from the last
checkpoints of their original runs, in copies of the case directories (UCD Sonic,
`$SCRATCH/fsi2gmsh/cases/g2_np32_t16/` and `g3_np48_t16/`); the original directories were
not modified.

## Runs (`audit.csv`, `runs/`)

| Run | From | To | Job | Node (CPU) | Ranks | Wall |
|---|---|---|---|---|---|---|
| L2 restart check `g2_np32_rstchk` | 11.25149454 s | 11.999897 s | 1270234 | sonic70 (Xeon Gold 6252) | 32 | 4.90 h |
| L2 continuation `g2_np32_t16` | 11.751560964 s | 15.999863 s | 1270235 | sonic78 (Xeon Gold 6542Y) | 32 | 15.05 h |
| L3 continuation `g3_np48_t16` | 12 s | 16 s | 1270236 | sonic74 (Xeon Gold 6252) | 48 | 94.03 h |

- Same build as the original runs: solids4foam `9e6d1bfb2` in `$SCRATCH/OpenFOAM/gmshpart-v2512`
  (binary unchanged since 17 Nov 2026, md5 `1f35280e…`), OpenFOAM v2512, GCC 11.5 `-O3` without
  `-march`; same job script (`../scripts/sonic_run.slurm`, restarts from the latest time), same ranks
  and decomposition. The original runs used Xeon Gold 6542Y nodes; two of these jobs ran on Xeon Gold
  6252 nodes (the 6542Y nodes were fully booked).
- Changes to the case (`runs/*/controlDict_diff.txt`): `startFrom latestTime` (set by the job
  script); for the continuations `endTime 16` and `purgeWrite 0` (every 0.25 s checkpoint kept).
- Each copy holds `constant/` and the restart time only; its `postProcessing/` starts at the restart
  time, and its `fsiResiduals.dat` holds the continuation only.

## Restart check

The checkpoints (binary, full precision) hold every field and old-time field, but the IQN-ILS secant
history (`couplingReuse 5`) is kept only in memory. A continuation therefore does not reproduce the
uninterrupted run bit for bit. `scripts/restart_check.py` compares each L2 continuation with the
original L2 run over their common steps (largest differences relative to the range of each signal
over the second before the restart):

| Comparison | Steps | u_x | u_y | drag (cylinder + flag) | lift | first step (forces) |
|---|---|---|---|---|---|---|
| from 11.2515 s, Xeon Gold 6252 (`restart_check_L2_from11.2515_6252node.csv`) | 2 646 | 9.3e-6 | 3.7e-6 | 2.9e-4 | 3.2e-4 | 2.0–5.7e-5 |
| from 11.7516 s, Xeon Gold 6542Y (`restart_check_L2_from11.7516_6542node.csv`) | 878 | 7.0e-6 | 2.9e-6 | 2.4e-4 | 4.0e-4 | 5.4–6.5e-5 |

- Both differ from the first step on, by the same amounts, on either node type: the difference
  comes from the missing secant history, not from the node type. The coupling iterations of the
  first steps differ (11.2515 s: 9, 6, 7, 3, 11, 13, 31 against 5, 6, 7, 5, 6, 7, 5).
- The displacement difference grows slowly (u_x: 4e-9 after 1 step, 4e-7 after 100, 9e-6 after
  2 646 steps); the force differences stay at the level of the step-to-step coupling error
  (2–4e-4 of the range, i.e. up to 0.19 N/m in lift).
- Accepted: the perturbation is of the size of the coupling tolerance and is
  applied once. On L1, tightening the tolerance to 1e-7, which perturbs every step at this level,
  changes every QoI by at most 0.012 % (`../sensitivity_L1/`).

## Merge (`scripts/merge_t16.py`)

For each level a merged case directory holds the original histories (tip displacement, forces,
forcesPlate, `fsiResiduals.dat`) for t ≤ restart time and the continuation's for t > restart time
(L2: the continuation replaces the original's steps 11.7516–12 s), with both logs linked (the
continuation log is read last). L2: 41 548 + 15 020 steps; L3: 60 000 + 20 000 steps.

## Audit (`audit.csv`)

- Slurm COMPLETED, exit 0, `End` in every log. No `DIVERGED`, FATAL, NaN or 1000-iteration linear
  solve; every solid and mesh-motion SNES solve converged.
- Coupling limit hits (50 iterations): restart check none; L2 continuation 4 (all accepted above
  the tolerance, max 1.2e-5); L3 continuation 251, 236 accepted above the tolerance (max 2.9e-4),
  at the same rate as before 12 s (104 in 10–12 s, 107 in 12–14 s, 144 in 14–16 s).
- Courant maximum 2.86 (L2), 2.06 (L3), as in the original coupled phases.
- Warnings: on L2 the time-name precision notes of `Time::setControls` and `Time::operator++` at
  the restart (harmless); otherwise only the unconverged-coupling warnings above.

## Scripts

| Script | Purpose |
|---|---|
| `scripts/restart_check.py` | Continuation against the uninterrupted run over common steps. |
| `scripts/merge_t16.py` | Merged case directory for the analysis scripts. |
| `scripts/coupling_stats_t16.py` | `../scripts/coupling_stats.py` with the phases extended to 16 s and the window before 16 s. |
| `scripts/compare_windows.py` | `../window_comparison.csv`. |
