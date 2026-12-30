# Hessenthaler Phase I with the full interface pressure condition (Section `sec:hessenthaler`)

**The paper takes its values from `../hessenthaler_final/`.** The results below are earlier ones, kept for the record.

Data behind the `full` columns and rows of Tables `tab:hessenthaler_results` and
`tab:hessenthaler_validation`, the L3 value of `tab:refvals_other`, and the Hessenthaler rows of
`tab:provenance2` and `tab:cost`. The acceleration-only and zero-gradient sensitivity runs are in
`../hessenthaler_rF/`.

- Case: the paper's `P_rF{0,1,2}_LUST_b02_mwp` set-up (same fluid meshes L1-L3, solid mesh,
  dt = 0.002 s, T = 45 s, LUST convection, beta = 0.2 outlet), unchanged except for the interface
  pressure condition and the rank counts.
- Build: solids4foam `ab0d18ba9` (PR #860; bit-identical results to the PR head `62860e03f`),
  OpenFOAM v2512, GCC 13.3 `-O2 -fno-tree-vectorize -march=znver2` (provenance class G13.3), MeluXina.
- Interface pressure: `movingWallPressure` with `viscousTerm yes`; the fluid carries no body force, so
  this is the full condition (acceleration and viscous terms).
- Coupling: IQN-ILS with AMI transfer, all-measure test at 1e-4, at most 60 iterations per step,
  `allowUnconvergedCoupling`, no absolute floor. Fluid: PIMPLE with up to 20 outer correctors and
  residual control (U, p at 1e-5).

## Runs

| Run | Interface pressure | Mesh | Ranks | Wall time (t = 0-45 s) | Core-hours |
|---|---|---|---:|---:|---:|
| `F_rF0` | full | L1 | 40 | 74 803 s | 831 |
| `A_rF0` | acceleration only (same build) | L1 | 40 | 70 116 s | 779 |
| `F_rF1` | full | L2 | 48 | 86 198 s | 1 149 |
| `F_rF2` | full | L3 | 128 | 129 812 s | 4 616 |

`A_rF0` separates the viscous term (`F_rF0 - A_rF0`, -0.068 mm) from all other code changes since the
paper's acceleration-only runs (`A_rF0` minus the paper's L1 acceleration-only value, +0.005 mm).
In the JSON and summary files the runs are keyed `P_rF0`-`P_rF2`.

## Files

| File | Content |
|---|---|
| `hfp_summary.csv` | per run and condition (`full`, `mwp` = acceleration only, `zg` = zero gradient; the last two copied from `../hessenthaler_rF/hv_pfv_summary.csv`): tip u_y window statistics (t = 40-45, 20-25, 5-10 s), centreline deviation from MRI, voxel velocity difference, coupling iterations per step |
| `hfp_differences.csv` | differences between meshes and between conditions for every QoI |
| `tip_wander.csv` | 5 s window means of the tip from t = 20 to 45 s, peak-to-peak range over t = 25-45 s, slope and standard deviation over t = 40-45 s |
| `coupling_residuals_summary.csv` | per run, over all steps and over t = 40-45 s: steps, steps at the iteration limit, mean iterations, medians and maxima of r1 and r2 at acceptance (also for the capped steps) |
| `hv_results_full.json` | full analysis output of the full-condition runs (window statistics, mean centreline, validation metrics) |
| `hv_results_acc860.json` | the same for `A_rF0` |
| `run_provenance_all.txt` | job, ranks, solids4foam commit, CPU model and exit status of each run (the build path is replaced by `<build>`) |

Per-step coupling records and the tip histories (about 8 MB together) are kept with the run archive
and are not copied here.
