# Results with the full interface pressure condition, viscous term at the wall faces

Derived data of the results computed with solids4foam `482fa4623` (an earlier head of PR #860):
the flexible-bottom cavity, the blob in treacle, the Womersley tube and the Robin-Neumann runs of
the manufactured solution, which the paper reports, and the reruns of the ring and of the
collapsible channel, which bound the effect of this build on the reported values. The results of
the other cases with the full condition are in `../fsi1_final/`, `../mok_final/`,
`../hessenthaler_fullp/`, `../hronturek_fsi2_gmsh_v2/` and `../hronturek_fsi3_gmsh_v2/`.

- **Build:** solids4foam `482fa4623`, OpenFOAM v2512, GCC 11.5 `-O3`, OpenMPI 5.0.5, PETSc 3.24.1,
  UCD Sonic. It lacks the later one-sided evaluation of the viscous term at sharp edges, which acts
  on no face of these cases: with solids4foam `62860e03f` the term is unchanged to the last bit on
  the final fields.
- **Interface pressure:** `movingWallPressure` (Dirichlet-Neumann) or `elasticWallPressure`
  (Robin-Neumann), `viscousTerm yes`. The Aitken runs of the manufactured solution use
  `fixedFluxPressure`, on which PR #860 does not act.

| Directory | Set-up | Paper |
|---|---|---|
| `cavity/` | Aitken; all-measure test at 1e-5 with an absolute floor of 1e-10 m; `tractionPatchSurfaceGradient`; L1-L4 at dt = 0.5, 0.25, 0.125, 0.0625 s. Each job also ran level 1 at the time step of its level (first row of each file) | `tab:cavity_refs`, `tab:refvals_other` |
| `blob/` | IQN-ILS; all-measure test at 1e-8 with a floor of 1e-9 m; 20 PIMPLE outer correctors; `tractionPatchSurfaceGradient`; `mesh.csv`: L1-L4 (factors 0.5 to 4), `time.csv`: time-step study on L2 | Section `sec:blob`, `tab:refvals_other` |
| `womersley/` | Robin-Neumann; either-measure test at 1e-6; factors 1, 2, 4 at 200 steps per period, factor 2 at 50-400 | `tab:womersley`, `tab:refvals_womersley` |
| `mms_robin_neumann/` | sin4 time factor; all-measure test at 1e-6, at most 1000 iterations; series names as in `../mms_fsi/study_2026-12/`. `c-A-sin4` is the check that the Aitken runs are unchanged | `tab:mms_fsi`, `tab:refvals_mms` |
| `ring/` | the 35 runs of the study, IQN-ILS and Robin-Neumann, flux treatment of the enclosed domain | `tab:provenance` (change from `../ring_added_mass_mwp/`) |
| `collapsible/` | Robin-Neumann; either-measure test at 1e-4; wall-midpoint histories on L1-L4 (columns: t, Dx, Dy, Dz, magnitude) | `tab:provenance` (change from `../collapsible_mesh_study/`) |

`coupling_stats.csv` (cavity, blob): coupled steps, mean and maximum iterations per step, and the
steps accepted by the absolute floor. `core_hours.csv`: wall time and cores of each job.

    python3 check_values.py

recomputes the quoted values and marks with `DIFFERS` the three that are not reproduced at the last
printed digit:

- the largest change of the ring ratio error against the reported values is 2.4e-5 percentage
  points (paper: 2.2e-5, which is the change against an intermediate rerun with solids4foam
  `0fcb7307c`);
- the Robin-Neumann error of the solid velocity is 2.05e-4 (paper: 2.06e-4), and its last
  temporal order of the solid displacement is 1.98 (paper: 1.99); both were rounded twice.
