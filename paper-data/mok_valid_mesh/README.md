# Mok lid-driven cavity (Section `sec:mok`)

Data behind the present solution in `tab:mok`, `fig:mok_refs` and `tab:refvals_mok`, and the checks
of `sec:mok`. The Kratos solution is in `../kratos_mok_lid_driven_cavity/` (runs `*_outletzgxy_fixopen`).

solids4foam `5456df797`, OpenFOAM v2512, GCC 11.5 `-O3`, UCD Sonic. Uniform n^2 fluid meshes,
n = 16, 32, 64, 96, 128, dt = 0.2, 0.1, 0.05, 0.025, 0.025 s, to t = 70 s; n x 8 high-order solid cells.

- Coupling: IQN-ILS, all-measure test at 1e-5, limit 100, full interface pressure condition.
- Fluid: relaxed PIMPLE outer correctors until the initial residuals fall below 1e-5 (p) and
  1e-7 (U), at most 200; linear solvers 1e-9; solid 1e-10.
- Mesh motion: `displacementLaplacian`, `quadratic inverseFaceDistance (interface inlet outlet)`,
  no non-orthogonal correction, side walls slip, openings fixed.

| File | Content |
|---|---|
| `mok_statistics.py`, `.txt` | statistics, changes, orders, provisional GCIs, comparison with Kratos and the published values, sensitivities |
| `results.csv` | per mesh: statistics, coupling iterations, outer correctors, mesh checks at every time step |
| `histories/`, `coupling/`, `mesh/` | per run and step: midpoint u_y (m); coupling iterations, last r1 and r2, outer correctors; mesh quality |
| `inputs/` | case dictionaries of the 128^2, 64^2 and tight 128^2 runs |
| `figure_statistics.csv` | values plotted in `fig:mok_refs`(b) |

Checks (`history_<run>.csv`): `n64_dt0.1`, `n64_dt0.025`; `n64_aitken`; `n64_either` (either-measure
test); `n64_standard_solid`, `n32_standard_solid`; `n128_tight` (coupling 1e-6, outer loop 1e-6 and
1e-8, linear 1e-10, solid 1e-11); `n64_loose_fluid` (outer loop 1e-4 and 1e-6);
`n64_motion_all_boundaries` (distance to all boundaries) and `n64_motion_fixed_walls` (side walls
fixed), both to be compared with `n64_loose_fluid`. `coupling_n128_loose_fluid_stopped.csv`: with the
loose outer loop the coupling on 128^2 does not converge at t = 14.6 s.

    python3 mok_statistics.py > mok_statistics.txt
