# MMS study of December 2026: the runs of the paper

Source of Table `tab:mms_fsi`, Fig. `fig:mms_fsi_convergence` and Table `tab:refvals_mms`. The paper's variant is the sin⁴ time factor (series names containing `sin4`), run with the normal solver start-up. The series without `sin4` are reruns of the non-rest variant (see `../nonrest_variant/README.md`), kept as diagnostics.

## Builds

- solids4foam `development` 0fcb7307c (with #756, #776 and #777), OpenFOAM v2512, PETSc 3.24, no local changes.
- **Sonic** (UCD, Xeon Gold 6542Y, GCC 11.5, OpenMPI 5.0.5, PETSc 3.24.1): every series of the first batch, including `c-A-sin4`, `c-R-sin4`, `s-A-sin4`, `t-A-sin4`. Environment `scripts/env.sh`.
- **LINUX_SERVER** (UCD, Linux, system OpenFOAM v2512 package, PETSc 3.24): the second batch, i.e. `c-{A,R}-sin4-leg6`, `c-{A,R}-sin4-all7`, `s-R-sin4`, `t-R-sin4`, `c-A-sin4-{ddtc,nO1,noFC,noSSG}`, `t-A-sin4-ddtc`. Environment `scripts/env_linux_server.sh`. The column `machine` of the CSV files says where each run was made.
- **Cross-machine check:** `c-A-sin4` and `c-R-sin4` were repeated on LINUX_SERVER (`results/errors_linux_server_check.csv`). Robin–Neumann agrees to 2e-9 on every level and Aitken to 1e-8 on n ≤ 32. On n64 and n128 the Aitken runs differ by up to 5.6e-4 and 1.6e-2 (pressure, n128); this is the sensitivity of the Aitken iteration at tolerance 1e-6 to round-off. The settings and tolerance comparisons below are made against the LINUX_SERVER rerun (same machine).

## Final configuration

`fluxConsistentPatches (outlet)`; `nOuterCorrectors 2`; `ddtCorr no`; `tractionPatchSurfaceGradient yes`; `requireAllResidualMeasures yes`, outer tolerance 1e-6, `nOuterCorr 1000`; solid `snes_atol 1e-13` (the round-off floor of the Newton residual). Robin–Neumann: `elasticWallPressure` with the viscous term, Robin pressure and flux tolerances 1e-6 and 1e-5 (scaled by 0.1 with the outer tolerance). The sin⁴ runs start from zero fields (no `--exactOldTime`).

`scripts/series.py list` prints every case and its `makeCase.py` arguments (paths of Sonic; on LINUX_SERVER `$HOME/mmsverif`). Each run directory also has an `ARGS` file.

**Manual edits after case generation.** Half-step cases at Δt = 6.25e-4 that stopped at the solid Newton round-off floor were rerun with `snes_stol "1e-12"` (`scripts/resub_stol.sh`): `s-{A,R}` n16, n32; `s-A-sin4` n16, n32, n64; `s-R-sin4` n16, n32. `s-A-sin4` n64 at Δt = 6.25e-4 also used `outerCorrAbsoluteTolerance 1e-10`, as the relative residual of the first, nearly motionless step cannot fall below the tolerance.

## Series names

| prefix | study |
|---|---|
| `c-` | combined refinement, Δt = 0.32/n |
| `s-` | space at fixed Δt = 1.25e-3 and 6.25e-4 |
| `t-` | time on a fixed mesh, Δt = 0.04 (or 0.02) to 1.25e-3 |
| `cf-` | flat variant (non-rest) |
| `f-` | fluid alone (`pimpleFluid`, exact interface motion; non-rest variant) |

Coupling: `A` Aitken, `R` Robin–Neumann. Suffixes: `leg6` either-measure test at 1e-6; `all6` all-measure at 1e-6; `all7` all-measure at 1e-7; `all7ts` 1e-7 with tighter field solvers; `ns` normal start-up (non-rest variant); `sin4` the paper's time factor; `ddtc` `ddtCorr yes`; `nO1` one outer corrector; `nO10` ten; `noFC` no flux-consistent outlet; `noSSG` no surface-gradient traction area; `dirU` Dirichlet outlet velocity. The sin⁴ series without another suffix use the final configuration (all-measure, 1e-6).

## results/

| file | content |
|---|---|
| `errors.csv` | L1, L2, L∞ errors at t = 0.1, 0.2, 0.3, 0.4 of every run (columns of `postProcessing/mmsFsiErrors/errors.dat`) |
| `errors_linux_server_check.csv` | the LINUX_SERVER repeats of `c-A-sin4`, `c-R-sin4` |
| `history.tar.xz` | per-step error history of every run (`history/<series>__<case>.dat`) |
| `coupling.csv` | coupling iterations per step (mean, max, including the predictor pass), steps at `nOuterCorr`, largest final residual1 and residual2, wall time, ranks |
| `tdiff.csv` | temporal differences on fixed meshes, ‖e(Δt) − e(Δt/2)‖ (L2, L∞) and their orders (`scripts/tdiff.py`, sequences in `scripts/tdiff_all.py`); fluid errors at each run's own cell centres, solid on the reference mesh |
| `fdiff.csv` | the same for the fluid-alone runs (`scripts/fdiff.py`) |
| `sextrap.csv` | spatial errors with the temporal error removed by field-wise Richardson extrapolation, e(Δt/2) + (e(Δt/2) − e(Δt))/3 (`scripts/sextrap.py`, `scripts/sextrap_all.sh`) |
| `tables_sin4.md` | all order and comparison tables of the sin⁴ variant (`scripts/tables_sin4.py results`) |
| `tables_nonrest.md` | the tables of the non-rest reruns (first batch) |

## scripts/

`series.py` (run matrix: list, make, submit), `run_one.slurm`, `buildlibs.slurm`, `collect.py` (runs → CSV), `merge_results.py` (Sonic + LINUX_SERVER → `results/`), `tdiff.py`, `tdiff_all.py`, `fdiff.py`, `sextrap.py`, `sextrap_all.sh`, `tables_sin4.py`, `figure_sin4.py` (Fig. `fig:mms_fsi_convergence`: `figure_sin4.py results ../../../figures/mms_convergence.pdf`), `figure_nonrest_diagnostics.py` (the multi-panel diagnostic figure of the non-rest reruns), `resub_stol.sh`, `env.sh`, `env_linux_server.sh`. The scripts take the case generator from `../../case` (override: `MMS_CASE`), write to and read from `runs/` and `collected/` under `MMS_ROOT` (default: the current directory) and load the build with `env.sh` (override: `MMS_ENV`).

## Cost

About 130 core-hours for the first batch (162 runs) and about 60 core-hours for the second (43 runs plus the 8 repeats). The longest run, Aitken n128 at tolerance 1e-7, took 2 h on 4 ranks.
