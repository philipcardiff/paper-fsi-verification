# Flexible-bottom cavity and blob in treacle: reported results and checks

Data of the solids4foam results of the paper for these two cases (`tab:cavity_refs`,
`tab:refvals_other`, Sections `sec:cavity` and `sec:blob`).

- **Build:** solids4foam `62860e03f`, OpenFOAM v2512, GCC 11.5 `-O3`, UCD Sonic. Serial, except
  the blob on L3 and L4 (4 ranks).
- **Interface pressure:** `movingWallPressure`, full condition (acceleration and viscous terms).
- **Mesh motion:** velocity Laplacian, `quadratic inverseFaceDistance (interface)`: the distance is
  evaluated at the first cell, so the diffusivity is finite at the interface.
- **Solid:** segregated, `tractionPatchSurfaceGradient yes`. It stops at a residual of 1e-6 relative
  to the first iteration or a step of 1e-10 relative to the displacement, whichever comes first.
- **Cavity:** Aitken; all-measure test at 1e-5 with a floor of 1e-10 m; dt = 0.5, 0.25, 0.125 and
  0.0625 s on L1-L4, to t = 200 s.
- **Blob:** IQN-ILS; all-measure test at 1e-8 with a floor of 1e-9 m; up to 20 fluid outer
  correctors; dt = 0.01 s, 0.005 s on L4, to t = 3 s.

| File | Content |
|---|---|
| `cavity/L<n>.csv` | driver output at the time step of level n; the row with `level` = n belongs to the sequence, the other is an added run on L1 (L2 in `L1.csv`) |
| `cavity/dt0.0625.csv` | L1-L3 at dt = 0.0625 s |
| `cavity/tight_L<n>.csv` | coupling 1e-7, floor 1e-12 m, fluid 1e-10, solid residual 1e-9, step 1e-12 and linear tolerance 1e-13 |
| `cavity/L4_history.csv` | histories of u_y and F_y on L4, and those of a run with the tight tolerances over the part completed (to t = 52.4 s, before the steady state) |
| `blob/mesh.csv`, `blob/time.csv` | L1-L4 (factors 0.5 to 4) and the time-step study on L2 |
| `blob/L4_coupling_tolerance.csv` | histories on L4 at tolerances 1e-8 and 1e-6, with both diffusivities |
| `blob/L2_checks.csv` | looser coupling and 100 outer correctors at the two smallest time steps (compare with `time.csv`); half the time step to t = 3 s (compare with `mesh.csv`) |
| `blob/time_flux_coefficient_1.csv` | time-step study with the coefficient of the time-derivative flux correction fixed at 1 |
| `blob/tight_solid_L1_L2.csv` | solid residual 1e-9, step 1e-12, absolute residual 3e-11, linear tolerance 1e-14 |
| `inverse_distance/` | the same studies with `quadratic inverseDistance`, whose diffusivity is singular on the interface faces, so that the mesh solver stops after one iteration (build `482fa4623`). `blob_coupling_tolerance.csv` was computed with an earlier form of the viscous term (`0fcb7307c`) |
| `zero_gradient/blob_mesh.csv` | blob with a zero normal pressure gradient on the interface, `quadratic inverseDistance`, tolerance 1e-8 (`0fcb7307c`); compare with `inverse_distance/blob/mesh.csv` |
| `statistics.csv` | per run: mesh-solver iterations and largest final residual, coupling iterations, steps at the limit and accepted by the floor, reason of convergence of the solid |
| `checkmesh.txt`, `point_difference.txt` | mesh quality at the output times; difference of the final fluid points between the two diffusivities |
| `core_hours.csv` | cost of each job, without the tight run on L4 (17.4 core-hours) |
| `scripts/` | case generation, job script, statistics; their environment variables are named at the top |

    python3 check_values.py

recomputes the values of the paper and marks with `DIFFERS` any that is not reproduced.

Limits:

- **Cavity L4**, tight tolerances: see `cavity/tight_L4.csv`; `cavity/L4_history.csv` holds its history only to t = 52.4 s.
- **Blob, `inverseDistance`, tolerance 1e-6 on L4:** this run stopped at t = 2.615 s, when the solid
  diverged. The comparison uses t = 2-2.6 s, over which the difference in u_y stays at 0.18-0.19%.
- **Blob, zero gradient against the full condition:** the two builds differ in other changes too, and
  both runs use `inverseDistance`.
- **Blob, time-step study:** the changes at the small time steps are not iterative, and fixing the
  flux coefficient leaves them the same; their cause was not identified.

`cavity/tight_L4.csv`: steady values on L4 with the reported and the tightened tolerances (relative changes 8e-6 in u_y, at the written precision, and 1.3e-6 in F_y; 17.4 core-hours).
