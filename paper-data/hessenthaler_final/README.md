# Hessenthaler flap, Phase I (Section `sec:hessenthaler`, coupling test of `sec:iterative_errors`)

Data behind `tab:hessenthaler_results`, `tab:hessenthaler_validation`, the L3 value of
`tab:refvals_other` and the coupling-test evidence of Section 6.2.

Full interface pressure condition, IQN-ILS with AMI, tolerance 1e-4, at most 60 iterations per step,
dt = 0.002 s, 75% linear / 25% linear-upwind convection, mesh-motion diffusivity
`quadratic inverseFaceDistance`. OpenFOAM v2512. All runs start from t = 0.

| Run | Fluid mesh | Solid mesh | Coupling test | End (s) | Machine |
|---|---|---|---|---:|---|
| `L1`, `L2`, `L3` | L1, L2, L3 | 12x8x65 | all-measure | 45 | MeluXina, GCC 13.3, solids4foam `ab0d18ba9`, 40, 48, 128 ranks |
| `L2_repeat` | L2 | 12x8x65 | all-measure | 80 | UCD Sonic, GCC 11.5, `62860e03f`, 12 ranks |
| `L2_solid_6x4x33` | L2 | 6x4x33 | all-measure | 45 | as `L2_repeat` |
| `L2_solid_24x16x130` | L2 | 24x16x130 | all-measure | 45 | as `L2_repeat`; stronger multigrid preconditioner for the solid |
| `L2_either` | L2 | 12x8x65 | either-measure | 80 | as `L2_repeat` |

The two commits give bit-identical results on one machine. A second L2 run on MeluXina gives the same
window mean as the first. The 6x4x33 mesh is nested in the other two in two directions only.

- `tip/<run>.csv.xz`: vertical tip deflection (mm) at every step.
- `steps/<run>.csv.xz`: coupling iterations, r1 and r2 at acceptance of every step.
- `mri_comparison.csv`: L1-L3 against the measurements.
- `hessenthaler_statistics.py`, `.txt`: every number quoted in the paper.

The solutions with the acceleration-only and zero-gradient pressure conditions are in
`../hessenthaler_rF/` and `../hessenthaler_fullp/`; they use another mesh-motion diffusivity.

`traction_area_check.csv`: static calculation of the flap alone, with the interface traction and
pressure of L1 at t = 45 s held fixed, and the deformed area of the traction boundary taken from
the adjacent cell (as in the runs) or evaluated at the boundary face: -0.0066 mm (-0.04%).
