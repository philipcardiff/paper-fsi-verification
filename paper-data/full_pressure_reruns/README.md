# Results with the full interface pressure condition, viscous term at the wall faces

Derived data of the results computed with solids4foam `482fa4623` (an earlier head of PR #860):
the Womersley tube, the Robin-Neumann runs of the manufactured solution, the ring and the
collapsible channel. The results of the other cases with the full condition are in
`../cavity_blob_final/`, `../fsi1_final/`, `../mok_final/`,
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
| `womersley/` | Robin-Neumann; either-measure test at 1e-6; factors 1, 2, 4 at 200 steps per period, factor 2 at 50-400 | `tab:womersley`, `tab:refvals_womersley` |
| `mms_robin_neumann/` | sin4 time factor; all-measure test at 1e-6, at most 1000 iterations; series names as in `../mms_fsi/study_2026-12/`. `c-A-sin4` is the check that the Aitken runs are unchanged | `tab:mms_fsi`, `tab:refvals_mms` |
| `ring/` | the 35 runs of the study, IQN-ILS and Robin-Neumann, flux treatment of the enclosed domain | `tab:provenance` (change from `../ring_added_mass_mwp/`) |
| `collapsible/` | Robin-Neumann; either-measure test at 1e-4; wall-midpoint histories on L1-L4 (columns: t, Dx, Dy, Dz, magnitude) | `tab:provenance` (change from `../collapsible_mesh_study/`) |

`core_hours.csv`: wall time and cores of each job.

    python3 check_values.py

recomputes the quoted values and marks with `DIFFERS` any that is not reproduced at the last printed
digit.
