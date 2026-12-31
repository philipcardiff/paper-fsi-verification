# Turek–Hron FSI2 on the v2 Gmsh family: final L1–L3 sequence

**L1 checks used in the paper** (coupling tolerance, time step, sharp-edge evaluation and fluid
correctors, with this build and these settings): `../hronturek_l1_checks/`.

Data behind `tab:hronturek_fsi2`, `fig:fsi2_histories` and `tab:refvals_fsi2`. These results replace
the earlier FSI2 sequence in `../hronturek_fsi2_gmsh/`, which is kept as history. That directory
also holds the L1 coupling-tolerance and time-step checks (`sensitivity_L1/`), which were run with
the earlier build on the same L1 fluid mesh.

- **Case:** FSI2 on the v2 Gmsh family of `../hronturek_fsi3_gmsh_v2/mesh_family/` (96 712, 191 266
  and 381 514 fluid cells; solid (62+368)×24, (88+520)×34 and (124+736)×48 cells; effective ratio
  r = 1.409). The time steps are 4e-4, 2.82843e-4 and 2e-4 s (scaled), constant from t = 0, to
  t = 16 s. L2 ends at t = 15.999863 s.
- **Inflow and solid:** parabolic inflow, mean 1 m/s, ramped as 0.5(1 − cos(πt/2)) for t < 2 s.
  Flag rigid to t = 2 s. ρ_s = 10 000 kg/m³, E = 1.4 MPa, ν = 0.4.
- **Build:** solids4foam `482fa4623` (an earlier head of PR #860), OpenFOAM v2512, GCC 11.5, UCD
  Sonic. L1 and L2 ran on Xeon Gold 6542Y nodes with 24 and 32 ranks; L3 ran on a Xeon Gold 6252
  node with 46 ranks.
- **Interface pressure:** full condition (acceleration and viscous terms). The viscous term is
  evaluated at the interface faces without the later sharp-edge filter, which was not tested on
  FSI2. The deformed traction area is evaluated at the faces (#756).
- **Fluid and solid:** PIMPLE with 3 outer, 3 pressure and 1 non-orthogonal correctors, linear
  solvers converged to 1e-9. Total-Lagrangian St Venant–Kirchhoff solid, PETSc SNES (rtol 1e-9,
  stol 1e-12, atol 1e-11).
- **Coupling:** IQN-ILS, all-measure test at 1e-6, at most 50 iterations per step, secant
  information of the last five steps reused, `allowUnconvergedCoupling yes`.
- **Runs:** each level is one segment from t = 0, Slurm COMPLETED with exit 0. Wall times are
  15.0 h, 45.7 h and 221.2 h, giving 360, 1 463 and 10 177 core-hours (1.20e4 in total). L3
  (job 1342364) has no FATAL, DIVERGED or NaN, every SNES solve converged, and its only warnings
  are the 124 accepted unconverged coupling steps (`runs/`).

QoIs: over the last five full u_y periods before t = 16 s (L3: 13.189–15.778 s), the mean
(max+min)/2 and the amplitude (max−min)/2 per period, averaged; frequency of u_y; drag and lift on
cylinder + flag per unit depth.

## Files

| File | Content |
|---|---|
| `fsi2_g123.csv`, `fsi2_g123.json` | per level: QoIs, per-period spreads, 4 ms-smoothed amplitudes, flag-only forces and coupling statistics (output of the paper's `ht_coupled_analysis.py --t-end 16 --periods 5 --drift-from 12`; lengths in m, forces in N/m) |
| `fsi2_orders.csv` | successive changes, observed orders, provisional GCIs and differences from the Featflow tables (`compute_orders_fsi2.py fsi2_g123.csv`) |
| `fsi2_compare_l123.csv` | differences from the earlier family level by level and from Featflow levels 3 and 4 (`compare_l123_fsi2.py fsi2_g123.csv ../hronturek_fsi2_gmsh/g123.csv`) |
| `fsi2_per_period.csv` | per-period duration, (max+min)/2 and amplitude of u_y, u_x, drag and lift from saturation to 16 s (`../hronturek_fsi2_gmsh/scripts/per_period.py`) |
| `fsi2_window_sensitivity.csv` | QoIs, changes and orders over every window of 3–5 full periods inside the QoI window (`../hronturek_fsi2_gmsh/scripts/window_sensitivity.py --t-start 13 --t-end 16`) |
| `window_12s/`, `window_comparison.csv` | the same analysis over the five periods before t = 12 s (`--t-end 12 --drift-from 8`) and its comparison with the window before 16 s (`../hronturek_fsi2_gmsh/extension_16s/scripts/compare_windows.py`) |
| `fsi2_coupling_l123.csv` | per level: coupled steps, mean and maximum iterations per step, steps at the limit, steps accepted above the tolerance, residual at acceptance (`coupling/coupling_stats_v2.py`) |
| `coupling/steps_at_limit.csv` | every step that reached 50 iterations: time, residual at acceptance, and (u_y − 1.27 mm)/82.6 mm |
| `histories/fsi2_gmsh_L{1,2,3}_histories.csv` | `t_s, ux_m, uy_m, drag_N_per_m, lift_N_per_m`, every time step, t = 7.5–16 s (5.5 MB in total; `../hronturek_fsi2_gmsh/figure/extract_histories.py --check`, largest difference from `fsi2_g123.csv` 8e-7) |
| `runs/fsi2_L*/` | `run_provenance.txt`, `case_setup.txt` and the plate pressure entry of each run |

The figure is drawn with the script of the earlier sequence:

    cd paper-data/hronturek_fsi2_gmsh/figure
    python3 fsi2_histories_figure.py --data-dir ../../hronturek_fsi2_gmsh_v2/histories \
        --out ../../../figures/fsi2_gmsh_histories.pdf

## Results (`fsi2_orders.csv`, `fsi2_compare_l123.csv`; mm, Hz, N/m)

| QoI | L1 | L2 | L3 | L1→L2 | L2→L3 | p | GCI (p) | L3 vs FF4 | FF 3→4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| u_x mean | −15.185 | −15.195 | −15.183 | −0.066% | +0.084% | – | – | −2.24% | −2.56% |
| u_x amplitude | 12.969 | 12.971 | 12.967 | +0.016% | −0.031% | – | – | +2.10% | +2.01% |
| u_y amplitude | 82.618 | 82.603 | 82.580 | −0.019% | −0.028% | – | – | +1.20% | +1.12% |
| frequency | 1.9358 | 1.9317 | 1.9312 | −0.215% | −0.025% | 6.2 | 0.004% | +0.06% | 0 |
| drag mean | 218.15 | 217.66 | 217.34 | −0.228% | −0.143% | 1.4 | 0.30% | +1.06% | +0.94% |
| drag amplitude | 80.767 | 80.298 | 79.795 | −0.581% | −0.626% | – | – | +2.76% | +2.52% |
| lift amplitude | 245.17 | 243.49 | 242.45 | −0.683% | −0.430% | 1.4 | 0.90% | +1.95% | +1.28% |

- Orders are given only where the changes are monotone and decreasing. No order is near the formal
  value of 2, so no Richardson value is given, and every GCI (F_s = 1.25, centred on L3) is
  provisional. The `CONDITIONAL` list in `compute_orders_fsi2.py` is inherited from the earlier
  family; neither QoI on it has an order here.
- L3 per-period spreads in the window are at most 0.042% (lift amplitude). Over the six 3–5-period
  windows the L3 values vary by at most 0.014% and the orders by at most 0.07.
- The u_x and u_y changes (0.03–0.08%) are of the size of the sharp-edge filter effect measured on
  FSI3 (at most 0.06% on L1), of the platform resolution (0.01–0.02%) and, for u_x, of the
  mesh-realisation effect measured on FSI3. They are not read as discretisation trends.
- Each L3 difference from Featflow level 4, except the frequency, has the sign of the Featflow level
  3→4 change and is 0.9–1.5 times its size.
- New minus earlier family: at most 0.04% on L1 (same fluid mesh, so code and settings only), and
  up to −0.47% (drag amplitude) and −0.32% (lift amplitude) on L3. The earlier family capped the
  flag-tip corner cell at about 0.3 mm on every level, whereas this family refines it (0.300, 0.212,
  0.150 mm). No FSI2 test separates the corner from the rest of the regenerated mesh.

## Coupling and the L1 checks

- **Iterations per step:** 4.40, 5.66 and 7.15 on L1–L3.
- **Steps at the limit:** none on L1. L2 has 7 steps at the limit, 5 of them accepted above 1e-6
  (at most 6.7e-6). L3 has 132 (0.19%), 124 of them accepted above 1e-6 (median 4.5e-6, at most
  4.4e-5). In the window, L3 has 33 steps at the limit, at most 2.4e-5. 98.5% of the L3 limit hits
  fall where u_y is beyond 0.8 of its amplitude from the mean.
- **Effect on the lift amplitude:** the 4 ms moving average lowers it by 0.074%, 0.073% and 0.086% on
  L1–L3. The L3 excess, about 0.013%, estimates the bias of the unconverged steps.
- **L1 checks** (`../hronturek_fsi2_gmsh/sensitivity_L1/`, earlier build, window before 12 s):
  halving Δt changes every QoI by at most 0.07%. This is at most a fifth of each v2 L2→L3 change,
  except the u_x amplitude, where it is 0.88. A tolerance of 1e-7 changes every QoI by at most
  0.012%, which is at most 0.13 of each L2→L3 change.
