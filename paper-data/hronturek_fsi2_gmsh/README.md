# Turek–Hron FSI2 on the Gmsh unstructured fluid family (levels 1–3)

**Superseded** by `../hronturek_fsi2_gmsh_v2/` (v2 family with refined flag-tip corners, full interface
pressure condition, build `482fa4623`). Kept as history and for the L1 checks in `sensitivity_L1/`,
which the paper still uses.

These are the FSI2 results of the paper (Section 5.3.1, Table `tab:hronturek_fsi2`, Figure
`fig:fsi2_histories`, Appendix E Table `tab:refvals_fsi2`). They replace the two-level FSI2 study on
the uniform block-structured family (1x, 2x), of which the paper keeps only the coupling-tolerance
result (tolerance 1e-5 inflates the lift amplitude by 13 % on 1x and 30 % on 2x; solids4foam
`tutorials/fluidSolidInteraction/TurekHron2006/verification/README.md`). The set-up is that of the
FSI3 Gmsh family (`../hronturek_fsi3_gmsh/`) with only the FSI2 material, inflow and time step.

## Files

| File | Content |
|---|---|
| `g123.csv`, `g123.json` | Output of `scripts/ht_coupled_analysis.py` on the three levels run to t = 16 s: QoIs over the last five full periods before t = 16 s, per-period spreads, 4 ms-smoothed amplitudes, flag-only forces, sliding windows, coupling statistics. Lengths in m, forces in N/m. |
| `orders.csv` | Successive changes, observed orders, conditional Richardson values and GCIs (u_x mean, drag amplitude), provisional GCIs (other monotone QoIs) and differences from the Featflow tables, from `compute_orders.py`. |
| `per_period.csv` | Per-period duration, (max+min)/2 and (max−min)/2 of u_y, u_x (mm), drag and lift (N/m) from t = 5 s to 16 s, per level (`scripts/per_period.py`). |
| `window_sensitivity.csv` | QoIs, level-to-level changes and orders for every window of 3–5 full periods inside the QoI window (t ≈ 13.19–15.78 s on L3; `scripts/window_sensitivity.py --t-start 13 --t-end 16`). |
| `window_comparison.csv` | QoIs, changes and orders over the window before 12 s (`window_12s/`) and before 16 s (`extension_16s/scripts/compare_windows.py`). |
| `audit.csv` | Original runs to t = 12 s, per level: Slurm job, node, ranks, wall time, PETSc SNES outcomes, coupling limits, warnings, Courant numbers, initial mesh check. The continuations are audited in `extension_16s/audit.csv`. |
| `coupling/coupling.csv` | Coupling iterations per step and residuals at acceptance by phase, t = 2–16 s (`extension_16s/scripts/coupling_stats_t16.py`). |
| `coupling/steps_at_limit.csv` | Every step that reached nOuterCorr = 50: time, combined residual at acceptance, u_y and its rate. |
| `coupling/coupling_per_step_L{1,2,3}.csv.gz` | Time, iterations and combined residual at acceptance of every coupled step to t = 16 s (`scripts/coupling_per_step.py`). |
| `figure/` | `extract_histories.py`, `fsi2_histories_figure.py` (paper Figure `fig:fsi2_histories`, `figures/fsi2_gmsh_histories.pdf`) and `data/fsi2_gmsh_L{1,2,3}_histories.csv` (t = 7.5–16 s at full time resolution: t, u_x, u_y, drag, lift per unit depth). |
| `histories/fsi2_gmsh_L{1,2,3}_overview_0-16s.csv` | The whole run, t = 0–16 s, subsampled every 2 ms (growth and saturation only; subsampling does not keep the extrema). |
| `extension_16s/` | Continuation of L2 and L3 from t = 11.75 and 12 s to 16 s: restart checks, audit, merge and comparison scripts, job records (own README). |
| `window_12s/` | `g123.*`, `orders.csv` and `window_sensitivity.csv` of the original runs over the window before t = 12 s (for `window_comparison.csv` and `sensitivity_L1/`). |
| `settings/L{1,2,3}/` | Case dictionaries (`system/`, `constant/`, `0/`), generator records (`gmsh_setup.txt`, `ht_coupled_setup.txt`, `shared_setup.txt`), `run_provenance.txt`, the Slurm output and the initial `checkMesh`/`blockMesh` logs of the original runs. `settings/L1/` also holds the full-deflection mesh check (job 1192519). The continuations change only `endTime` (16) and `purgeWrite` (0). |
| `sensitivity_L1/` | L1 checks (Section 5.3.1): coupling tolerance 1e-7, Δt halved, and the L1 run to 16 s used here; QoI changes, coupling statistics, per-period values, audit, job records (own README). |
| `scripts/` | `ht_coupled_analysis.py` (copy, unchanged, of `~/claude-runs/fsi3ho/scripts/`, md5 `2b5f404f…`), the analysis scripts above, `audit_logs.sh` (log audit run on Sonic), and the case generator and job scripts (`mk_fsi2_case.py`, `apply_shared*.py`, `sonic_run.slurm`, `sonic_peakcheck.slurm`, `meshcheck.sh`; they read the FSI3 inputs in `~/claude-runs/fsi3gmsh`). |

No field data are kept. The logs and the checkpoints are on UCD Sonic: original runs in
`/scratch/pcardiff/fsi2gmsh/cases/g{2_np32,3_np48}/` (checkpoints t = 11.25–12 s), continuations in
`cases/g{2_np32,3_np48}_t16/` (every 0.25 s checkpoint to 16 s), L1 in
`/scratch/pcardiff/fsi2gmsh_l1sens/cases/g1_long16/`.

## Commands

```bash
# on Sonic, /scratch/pcardiff/fsi2gmsh: merged cases (original to the restart time + continuation)
python3 merge_t16.py cases/g2_np32 cases/g2_np32_t16 11.751560964 analysis16/L2
python3 merge_t16.py cases/g3_np48 cases/g3_np48_t16 12 analysis16/L3
ln -s /scratch/pcardiff/fsi2gmsh_l1sens/cases/g1_long16 analysis16/L1
cd analysis16      # numpy 1.23 there: sitecustomize shim np.trapezoid = np.trapz on PYTHONPATH
python3 scripts/ht_coupled_analysis.py --case L1=L1 --case L2=L2 --case L3=L3 \
    --t-end 16 --periods 5 --drift-from 12 --json g123.json --csv g123.csv
python3 scripts/per_period.py L1=L1 L2=L2 L3=L3 > per_period.csv
python3 scripts/window_sensitivity.py L1=L1 L2=L2 L3=L3 --t-start 13 --t-end 16 > window_sensitivity.csv
python3 extension_16s/scripts/coupling_stats_t16.py L1=L1 L2=L2 L3=L3 \
    --limits-csv coupling/steps_at_limit.csv > coupling/coupling.csv
for L in L1 L2 L3; do python3 scripts/coupling_per_step.py $L | gzip > coupling/coupling_per_step_$L.csv.gz; done
python3 figure/extract_histories.py --case L1=L1 --case L2=L2 --case L3=L3 --t-end 16 \
    --out-dir figure/data --check g123.csv --overview-dir histories   # largest difference from g123: 3e-6
# here
python3 compute_orders.py g123.csv > orders.csv
python3 extension_16s/scripts/compare_windows.py window_12s/g123.csv g123.csv > window_comparison.csv
cd figure && python3 fsi2_histories_figure.py --out ../../../figures/fsi2_gmsh_histories.pdf
```

The L1 row of `g123.csv` equals `sensitivity_L1/long16_t16.csv` to 3e-10 (numpy versions).
`window_12s/` was produced by the same scripts with `--t-end 12 --drift-from 8` on the original
runs (`window_sensitivity.py` with its defaults).

## Set-up (verified against the case files)

- **Build:** solids4foam `9e6d1bfb2` (`9e6d1bfb270345d08dfac2a2ecc65ae84e4b0a25` in every
  `run_provenance.txt`), branch `verification/fsi3-gmsh-partitioned`, the build of the FSI3 Gmsh
  L1–L2 runs (`/scratch/pcardiff/OpenFOAM/gmshpart-v2512`); OpenFOAM v2512
  (`_87ed40d256-20251219`), `linux64GccDPInt32Opt`, GCC 11.5 `-O3`, UCD Sonic.
- **Fluid meshes:** Gmsh levels 1–3 of the FSI3 family (96 712, 194 183, 387 219 cells; points md5
  checked by the generator). **Solid:** two-block plate 430 × 24, 608 × 34, 860 × 48 cells; St
  Venant–Kirchhoff, ρ_s = 10 000 kg/m³, E = 1.4 MPa (μ_s = 0.5 MPa), ν = 0.4, plane strain, total
  Lagrangian, PETSc SNES (newtonls, basic line search, rtol 1e-9, stol 1e-12, **atol 1e-11**).
- **Inflow:** parabolic, mean 1 m/s (`maxValue 1.5`), ramp 0.5(1 − cos(πt/2)) for t < 2 s. Flag
  rigid to t = 2 s (coupling start).
- **Time step:** 4e-4, 2.828e-4, 2e-4 s (= 4e-4/√2^(L−1)), constant from t = 0, BDF2, to t = 16 s:
  1 290, 1 830 and 2 590 steps per period. L2 ends at t = 15.999863 s (Δt does not divide 16).
- **Fluid, mesh motion, coupling:** as FSI3: `linearUpwind grad(U)` (unlimited least squares),
  PIMPLE 3/3/1, absolute tolerances 1e-9, `movingWallPressure` (acceleration only),
  `meshMotionTotalDisplacement` (diffusionElastic, inverseDistance 2(plate cylinder)), IQN-ILS,
  `outerCorrTolerance 1e-6`, `nOuterCorr 50`, `couplingReuse 5`, `requireAllResidualMeasures yes`,
  `allowUnconvergedCoupling yes`, predictor on, relaxation 0.05.
- **Deviation from FSI3:** only `snes_atol 1e-11` (see `~/claude-runs/fsi2gmsh/README.md`: the first
  L2 attempt, job 1191592, aborted in the first coupled step when rtol 1e-9 required a residual
  below its round-off floor; all three levels were then regenerated and run from t = 0).

## Runs and audit (`audit.csv`, `extension_16s/audit.csv`)

| Level | Segment | Job | Node (CPU) | Ranks | Wall | Coupled steps |
|---|---|---|---|---|---|---|
| L1 | t = 0–16 s | 1240153 | Xeon Gold 6542Y | 24 | 14.2 h | 35 000 |
| L2 | t = 0–12 s | 1191708 | sonic79 (Xeon Gold 6542Y) | 32 | 27.91 h | 35 355 |
| L2 | t = 11.7516–16 s | 1270235 | sonic78 (Xeon Gold 6542Y) | 32 | 15.05 h | 15 020 |
| L3 | t = 0–12 s | 1192236 | sonic86 (Xeon Gold 6542Y) | 48 | 90.96 h | 50 000 |
| L3 | t = 12–16 s | 1270236 | sonic74 (Xeon Gold 6252) | 48 | 94.03 h | 20 000 |

The L1 run to 16 s is a fresh run, bit-identical to the original L1 run (job 1191707) up to t = 12 s
(`sensitivity_L1/repeatability_check.txt`). L2 and L3 were continued from their last checkpoints
(binary, full precision) with the same build, ranks and decomposition. All segments: Slurm
COMPLETED, exit 0, `End` in the log. The L2 steps after 11.7516 s are those of the continuation.

- **Continuation (`extension_16s/`):** the checkpoints hold every field and old-time field but not
  the IQN-ILS secant history (`couplingReuse 5`), so a continuation is not bit-identical. Two
  continuations of L2 from its checkpoints, from 11.2515 s on a Xeon Gold 6252 node (job 1270234,
  to 12 s) and from 11.7516 s on a Xeon Gold 6542Y node like the original (job 1270235), differ from
  the uninterrupted run from the first step on, in the same way on both node types. The largest
  differences, relative to the range over the preceding second, are 9e-6 (u_x) and 4e-6 (u_y)
  of the tip displacement and 2–4e-4 of the forces over 2 646 and 878 common steps; the forces
  differ by up to 6.5e-5 on the first step. The coupling iterations differ in the first steps (restart 9, 6, 7, 3, 11 against
  5, 6, 7, 5, 6), as expected without the reused secants. The difference is accepted: it is of the
  size of the coupling tolerance, applied once.
- **PETSc:** no `DIVERGED` reason in any log; every solid and mesh-motion SNES solve converged.
  No FATAL error, no NaN, no 1000-iteration linear solve in the continuations.
- **Coupling (all-measure test, 1e-6, limit 50), t = 2–16 s:** iterations per step 4.44, 5.57, 8.38
  (window, the common interval 13.19–15.78 s: 4.9, 6.4, 10.4; maximum 38, 50, 50). L1: every step converged. L2: 11 steps at the limit,
  all accepted above the tolerance (max 7.2e-5; none in the window). L3: 549 steps (0.8 %) at the
  limit, 518 accepted above the tolerance (median 4.2e-6, max 7.6e-4 at t ≈ 6–8 s; in the window
  161 at the limit, 150 above the tolerance, max 2.9e-4), 99 % of them at |u_y| > 0.8 of the
  amplitude. The L3 limit hits per 2 s: 1, 0, 42, 151, 104, 107, 144 (2–16 s). Residual at acceptance
  of the other steps: median 6.4–6.5e-7.
- **Effect of the unconverged steps:** the 4 ms moving average lowers the lift amplitude by 0.12 %
  on L3 against 0.07 % on L1–L2 (`lift_amplitude_smoothed`), i.e. about 0.04 % on L3. High-pass (4 ms)
  lift residual: up to 6.5 N/m on L3 in the window before 16 s (t = 15.63 s, at a limit hit); up to
  4.5 N/m in the window before 12 s, against 1.4 N/m away from the limit hits (original analysis).
- **Other warnings:** time-name precision notes on L2 (`Increased the timePrecision`; at each L2
  restart also `Time::setControls`), harmless.
- **Courant number (log maximum):** rigid phase 1.25, 1.41, 1.92; coupled phase 4.40 (L1), 2.87,
  2.06; continuations 2.86 (L2) and 2.06 (L3).
- **Mesh:** initial `checkMesh` OK (max non-orthogonality 28.5°, 38.8°, 44.6°). At full deflection
  (L1 copy restarted from t = 8, job 1192519, `settings/L1/peak_checkMesh_t8.07-8.16.log`): max
  non-orthogonality 43.7–57.9°, skewness ≤ 0.85, Mesh OK, against 31–39° at the checkpoints up to
  t = 7.25 s (between the peaks). (Job 1192519 ended with Slurm state FAILED, exit 1, although its
  solver run reports `run exit=0`; it is an auxiliary copy, not a result.) L2 and L3 were not
  checked at full deflection; the total-displacement mesh motion does not drift, and the L3 run
  completed to 16 s.

## Results (window: last five full u_y periods before t = 16 s; L3: 13.192–15.782 s)

| QoI | L1 | L2 | L3 | L1→L2 | L2→L3 | p | Richardson | GCI | Featflow L4 | L3 vs FF | FF L3→L4 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| u_x (max+min)/2 (mm) | −15.189 | −15.215 | −15.225 | −0.17 % | −0.07 % | 2.65 | −15.232 (c) | 0.056 % (c) | −14.85 | −2.5 % | −2.6 % |
| u_x amplitude (mm) | 12.972 | 12.990 | 12.992 | +0.14 % | +0.01 % | 7.5 | – | 0.001 % (p) | 12.70 | +2.3 % | +2.0 % |
| u_y (max+min)/2 (mm) | 1.277 | 1.285 | 1.238 | +0.6 % | −3.6 % | – | – | – | 1.30 | −4.7 % | +4.8 % |
| u_y amplitude (mm) | 82.618 | 82.650 | 82.707 | +0.04 % | +0.07 % | – | – | – | 81.6 | +1.4 % | +1.1 % |
| frequency (Hz) | 1.9356 | 1.9319 | 1.9306 | −0.19 % | −0.07 % | 3.0 | – | 0.05 % (p) | 1.93 | +0.03 % | 0 |
| drag (max+min)/2 (N/m) | 218.19 | 217.75 | 217.65 | −0.20 % | −0.04 % | 4.3 | – | 0.02 % (p) | 215.06 | +1.2 % | +0.9 % |
| drag amplitude (N/m) | 80.80 | 80.36 | 80.17 | −0.54 % | −0.24 % | 2.40 | 80.03 (c) | 0.23 % (c) | 77.65 | +3.3 % | +2.5 % |
| lift amplitude (N/m) | 245.22 | 243.68 | 243.22 | −0.63 % | −0.19 % | 3.5 | – | 0.10 % (p) | 237.8 | +2.3 % | +1.3 % |
| lift amplitude, 4 ms average | 245.04 | 243.50 | 242.93 | −0.63 % | −0.23 % | 2.9 | – | 0.17 % (p) | 237.8 | +2.2 % | |

- r = (387 219/96 712)^(1/4) = 1.415; Δt reduced by √2 per level (scaled).
- Orders only where the changes are monotone and decreasing. The 4 ms-average rows are a force-noise
  diagnostic, not QoIs; their GCIs are provisional whatever the order. (c): conditional Richardson value and
  GCI (F_s = 1.25, observed order, centred on L3) for the two QoIs with orders near the formal 2,
  stable over the windows (2.64–2.66 and 2.1–2.4) and with temporal and iterative changes on L1 of
  at most a seventh of their L2→L3 changes (`sensitivity_L1/`, window before 12 s); conditional on
  the order persisting, these errors having been measured on L1 only. (p): provisional GCI for the
  other monotone QoIs, whose orders lie well above 2; no Richardson value.
- Featflow (FeatflowFSI tables, Δt = 0.0005 s): level 4 is the reference (category C); level 3:
  u_x −14.48 ± 12.45 mm, u_y 1.24 ± 80.7 mm, drag 213.05 ± 75.74, lift 0.84 ± 234.8 N/m, 1.93 Hz.
  Except for the frequency and the near-zero u_y mean, every L3 difference from level 4 has the sign
  of the Featflow level 3→4 change and is 1.0–1.8 times as large: the Featflow levels approach our
  values. The conditional Richardson values differ from level 4 by −2.6 % (u_x mean) and +3.1 %
  (drag amplitude). L1 differs by 0.3–4.1 %. Summary values of Turek and Hron (2006) (for
  information): u_x −14.58 ± 12.44, u_y 1.23 ± 80.6, drag 208.83 ± 73.75, lift 0.88 ± 234.2, 2.0 Hz.
- Earlier uniform family, 2x (21 344 fluid cells, Δt = 5e-4): differences from Featflow 0.5–3.1 %,
  lift amplitude +7.8 % (1x +7.9 %), frequency +1.8 %.
- L1 checks (`sensitivity_L1/changes.csv`, window before 12 s) against the L2→L3 changes here:
  Δt halved changes the u_x mean, the drag amplitude and the frequency by at most a seventh of them
  (0.14, 0.13, 0.01), the drag mean by a third, the lift amplitude by 0.38 of it (opposite sign) and
  the u_x amplitude by 2.6 times it; tolerance 1e-7 changes the lift amplitude by 1/16 of its L2→L3
  change (0.012 %), the u_x mean and the drag amplitude by 1/14 and 1/28 of theirs, and the u_x
  amplitude by 0.38 of its own.

## Periodicity and window (`per_period.csv`, `window_sensitivity.csv`, `window_comparison.csv`)

The amplitude saturates at t ≈ 7.5 s. The per-period amplitudes are then modulated slowly, alike on
all levels, and settle by t ≈ 12.6 s: lift amplitude on L3 252.2 (period from 7.49 s), 251.9, 245.1,
240.9, 240.9, 243.1, 244.1, 244.0, 243.5, 243.0, then 242.9–243.3 N/m from 12.67 s to 16 s (L2
243.5–243.7, L1 245.1–245.3 N/m). Within the QoI window the L3 per-period values span 0.10 % (lift
amplitude), 0.07 % (drag amplitude), 0.02 % (drag mean), 0.01 % (u_x amplitude), 0.005 % (u_x mean),
0.001 % (u_y amplitude); the period is constant to 0.001 %.

Over the 6 windows of 3–5 full periods inside the QoI window:
- the L3 values vary by at most 0.025 % (drag amplitude), 0.015 % (lift amplitude), ≤ 0.007 % for the
  others except the near-zero u_y mean (0.03 %);
- the L2→L3 changes vary by at most 0.022 percentage points (drag amplitude −0.235 to −0.257 %, lift
  amplitude −0.187 to −0.203 %);
- the orders: u_x mean 2.64–2.66, drag amplitude 2.14–2.40, frequency 3.01, lift amplitude
  3.31–3.52, drag mean 3.8–4.4, u_x amplitude 7.4–7.7; u_y amplitude never monotone-decreasing.

Window before 12 s against before 16 s (`window_comparison.csv`): the earlier window lies in the
modulation and places the lift amplitude 0.37 %, 0.34 % and 0.25 % below its settled value on L1–L3,
so its L2→L3 change is −0.10 % instead of −0.19 % (order 5.2 instead of 3.5). The u_x amplitude
changes by −0.05 to −0.07 %, the drag amplitude by +0.04 to +0.07 %, the drag mean by +0.05 %, the
near-zero u_y mean by −0.2 to −0.3 %, the other QoIs by ≤ 0.007 %. The orders of the u_x mean and
the drag amplitude were 2.55 and 2.14 over the earlier window.

## Cost

L1 14.2 h on 24 ranks to 16 s (341 core-h). L2 27.9 h + 15.1 h on 32 ranks (1 375 core-h). L3 91.0 h
+ 94.0 h on 48 ranks (8 880 core-h); about 1.06e4 core-h in total, plus the L2 restart check (4.9 h
on 32 ranks, 157 core-h). Coupled phase after saturation: 1.57, 3.6 and 9.07 s per step on Xeon
Gold 6542Y; the L3 continuation on Xeon Gold 6252 took 16.9 s per step.
