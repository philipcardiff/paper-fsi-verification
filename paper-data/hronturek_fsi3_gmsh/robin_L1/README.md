# Turek–Hron FSI3, Gmsh level 1: Robin–Neumann against IQN-ILS coupling

Evidence for the coupling comparison of the "FSI3 time step and coupling" paragraph of Section
5.3.1 (`sec:fsi23`) and for the FSI3 entry of the coupling-cost statement in the Synthesis
(`sec:synthesis`). The level-1 FSI3 case of `../README.md` was run with Robin–Neumann coupling;
everything else is the shared set-up.

## Set-up

- **Case:** a copy of the level-1 production case `fsi3gmsh/cases/g1_np24` (IQN-ILS): same mesh,
  Δt = 2e-4 s, end time 6.2 s, fluid and solid solvers and tolerances, mesh motion, and
  `requireAllResidualMeasures yes`. Sonic `$SCRATCH/fsi3gmsh_l1robin/cases/g1_robin`.
- **Build:** solids4foam `9e6d1bfb2` (`9e6d1bfb270345d08dfac2a2ecc65ae84e4b0a25`) in
  `$SCRATCH/OpenFOAM/gmshpart-v2512`, OpenFOAM v2512, `linux64GccDPInt32Opt`; the build
  of the baseline (`settings/run_provenance.txt`).
- **Differences from the baseline** (only the coupling and the fluid plate conditions):
  - plate pressure `elasticWallPressure` (Robin), default `hsModel secant`, seed
    `thicknessLimited`: the acceleration-only form, with the interpolated solid acceleration and no
    viscous or solid-stress terms;
  - plate velocity `elasticWallVelocity`; pimpleFluid `robinKinematicConsistency` on (default);
  - coupling `fixedRelaxation` with `relaxationFactor 1` (unrelaxed fixed-point iterations), as in
    the TurekHron2006 tutorial's robin variant;
  - convergence: `outerCorrTolerance 1e-6` and the all-measure test, as for IQN-ILS, plus the
    Robin criteria at their code defaults (`robinPressureTolerance`, `robinFluxTolerance` 1e-5) and
    `robinStallToleranceFactor 1` (no acceptance of a stalled step above the tolerances);
  - `nOuterCorr 300` (IQN-ILS 50); `allowUnconvergedCoupling yes` as in the baseline (never acted).
  - Full dictionary: `settings/fsiProperties.robin`.
- **Start:** the rigid, uncoupled Dirichlet–Neumann phase to t = 2 s was run with the baseline's
  own files (ClockTime 1 463 s, baseline 1 450 s), and the fluid plate `p`/`U` types in
  `processor*/2` were then switched to the Robin conditions (`settings/to_robin.py`). Both
  couplings therefore start from the same t = 2 s state.
- **Jobs** (`settings/sonic_run.slurm`, restart-safe; 24 ranks on one Xeon Gold 6542Y node, the
  CPU type of the baseline):
  - 1199727: rigid phase to t = 2 s (node sonic81) and a coupled test to t = 2.1 s (500 steps,
    14.2 iterations per step, all converged);
  - 1202503: coupled phase t = 2 → 6.2 s (node sonic84), ClockTime 47 416 s, exit 0.
  - Slurm output: `settings/slurm-g1_robin-test-1199727.out`, `settings/slurm-g1_robin-1202503.out`.
- Logs and postProcessing on the Mac: `~/claude-runs/fsi3gmsh/results/g1_robin/`
  (`log.solids4Foam.rigid`, `log.solids4Foam.robin.from2`, 1.0 GB, not copied here).

## Analysis

```bash
python3 ~/claude-runs/fsi3ho/scripts/ht_coupled_analysis.py \
  --case g1=~/claude-runs/fsi3gmsh/l1sens_base_g1 \
  --case g1_robin=~/claude-runs/fsi3gmsh/results/g1_robin \
  --t-end 6 --n-outer 300 --json g1_robin.json --csv g1_robin.csv
python3 compare_couplings.py g1_robin.csv ../g123.csv ../sensitivity_L1/changes.csv > qoi_comparison.csv
python3 extract_iterations.py <g1_robin>/postProcessing/fsiResiduals.dat > iterations_per_step.csv
python3 summarise_coupling.py iterations_per_step.csv > coupling_summary.txt
```

| File | Content |
|---|---|
| `g1_robin.csv`, `g1_robin.json` | `ht_coupled_analysis.py` output, baseline (`g1`) and Robin–Neumann (`g1_robin`) rows (m, N/m, Hz). |
| `qoi_comparison.csv` | QoIs of both couplings, relative and absolute differences, next to the tolerance-1e-7 and L1→L2 changes. |
| `iterations_per_step.csv` | Every coupled step (t = 2.0002–6.2 s): iterations, r1, Robin pressure and flux residuals and `robinConvergenceState` at acceptance. |
| `coupling.csv` | Iterations, residuals at acceptance and wall time of both couplings. |
| `coupling_summary.txt` | Output of `summarise_coupling.py`. |
| `audit_solid_failures.txt` | `../sensitivity_L1/runs/g1_dt1e-4/audit_solid_failures.py 1e-6` on the full log. |
| `settings/` | `fsiProperties.robin`, `controlDict`, `to_robin.py`, `sonic_run.slurm`, `robin_setup.txt`, `robin_switched.txt`, `run_provenance.txt`, Slurm output. |

QoI window: the last five full u_y periods before t = 6 s, 4.926–5.840 s for both runs.

## Results

| QoI | IQN-ILS | Robin–Neumann | Δ | Δ tol 1e-7 | L1→L2 |
|---|---|---|---|---|---|
| u_x (max+min)/2 (mm) | −2.88981 | −2.88983 | −0.0007 % | −0.0005 % | −1.77 % |
| u_x amplitude (mm) | 2.73697 | 2.73698 | +0.0005 % | +0.0004 % | +1.65 % |
| u_y amplitude (mm) | 34.9818 | 34.9819 | +0.0002 % | +0.0002 % | +0.74 % |
| frequency (Hz) | 5.47138 | 5.47138 | −0.0001 % | −0.0000 % | +0.04 % |
| drag (max+min)/2 (N/m) | 460.987 | 460.986 | −0.0001 % | −0.0001 % | +0.04 % |
| drag amplitude (N/m) | 28.4268 | 28.4269 | +0.0006 % | +0.0019 % | −0.50 % |
| lift amplitude (N/m) | 163.692 | 163.689 | −0.0018 % | −0.0022 % | −1.70 % |
| lift (max+min)/2 (N/m) | 2.736 | 2.731 | −0.005 N/m | | |

- Every QoI agrees to ≤ 0.002 %, the size of the change from tightening the IQN-ILS tolerance to
  1e-7 and 20–900 times smaller than the L1→L2 changes. The lift midrange is near zero (period
  spread 0.075 N/m); its difference, 0.005 N/m, is 0.003 % of the lift amplitude.

| Coupling | IQN-ILS | Robin–Neumann |
|---|---|---|
| iterations per step, t = 2–6 s (mean, max) | 5.05 (20) | 8.85 (18) |
| iterations per step, QoI window (mean, max) | 4.87 | 8.24 (11) |
| steps at the iteration limit | 0 / 20 000 (limit 50) | 0 / 20 000 (limit 300) |
| r1 at acceptance, median (max) | 5.7e-7 (1.0e-6) | 3.3e-7 (1.0e-6) |
| ClockTime, coupled phase t = 2–6.2 s | 33 509 s (9.3 h) | 47 416 s (13.2 h) |
| ClockTime, t = 0–6.2 s | 34 959 s (9.7 h) | 48 879 s (13.6 h) |

- Robin–Neumann iterations: 12.4 per step for t = 2–2.5 s (growth of the oscillation), 8.2 per
  step from t = 3 s (maximum 11). Iterations = residual1 lines per step in the log minus one
  (IQN-ILS, `../coupling.csv`) = last `outerCorrector` of the step in `fsiResiduals.dat`
  (Robin–Neumann); the two counts agree for the Robin–Neumann log.
- Iteration ratio 1.75, wall-time ratio 1.42: a Robin–Neumann iteration costs about 20 % less
  than an IQN-ILS iteration in this build (not profiled). The two jobs ran on different nodes of
  the same type (sonic90 and sonic84) and are single runs, so the wall times carry node-to-node
  noise of a few per cent.
- `elasticWallPressure` reports a best contraction factor of 0.29 for the squeeze modes of the
  flag, which is wetted on both sides (`l = c_p Δt ≈ 2.2 cm` against a half-thickness of 1 cm).
  The secant scale of the Robin coefficient relative to its seed had a median of 1.50 over all
  iterations (range 0.68–2.85).

## Audit (`log.solids4Foam.robin.from2`)

- `robinConvergenceState` = 1 (all criteria met) in all 21 000 coupled steps (t = 2.0002–6.2 s);
  no stall acceptance (state 2) and no unconverged step (state 0).
- At acceptance: max r1 = 9.9986e-7; max log `FSI residual2 norm` = 9.48e-7; max Robin
  pressure-change residual = 9.9996e-6 (tolerance 1e-5; this criterion was close to binding);
  max leakage-flux residual = 1.10e-7.
- 0 lines with "did not converge", "DIVERGED", "FATAL" or "Warning" (391 522 converged nonlinear
  solves); 0 solid SNES/KSP failures (`audit_solid_failures.txt`).
- The Robin pressure and flux criteria are tests that IQN-ILS does not have.
