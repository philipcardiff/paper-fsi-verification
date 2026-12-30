# Reference values (Appendix `app:reference_values`)

`reference_values.csv` holds, in machine-readable form, the values of the
"Reference values" appendix of the paper (`appendixReferenceValues.tex`,
Tables `tab:refvals_*`), so that another code can be compared with them
without the solids4foam case files.

Each row is one quantity of interest (QoI) of one case. Columns:

| Column | Content |
|---|---|
| `case` | benchmark (tutorial name where one exists) |
| `quantity` | the QoI |
| `definition` | how the QoI is evaluated: point, time window, statistic |
| `units` | units of `finest_value`, `extrapolated_value` and `reference_value` (a scale such as `1e-5 m` multiplies the value) |
| `finest_level` | our finest mesh level and time step (levels are named L1, L2, ... from the coarsest; `n` for uniform square meshes; 1x-8x for the uniform Turek-Hron family) |
| `finest_value` | our value on that level |
| `extrapolated_value` | Richardson value, where the rules of Section 4.2 of the paper allow one |
| `uncertainty`, `uncertainty_type` | GCI (labelled conditional or provisional where so in the paper), finest-level error against an exact reference, a last change, or a difference from the reference |
| `reference_value`, `reference_source`, `reference_category` | the reference and its category (A exact, B independently converged, C partly quantified, D no qualified independent reference; Table 1 of the paper) |
| `status` | `final`, `pending` where the result is being recomputed, or `sensitivity` for a variant kept as a sensitivity check |
| `paper_table`, `source` | the appendix table and the table, section or paper-data file the value is taken from |

Every value is copied from the paper's tables and text, except the collapsible-channel
extrema, which are read from the stored wall-midpoint histories in
`../collapsible_mesh_study/` (`F4.dat`, the L4 run, and `oomph_extrapolated_dt160.csv`)
as the vertex of the parabola through the three stored values nearest each extremum,
the method of the tutorial driver (it reproduces the driver's first trough,
`troughValue` in `mesh_study.csv`, to all digits).

The computed ring values are those of the IQN-ILS rerun with the full interface
pressure condition (acceleration, viscous and body-force terms, mean removed in the
enclosed fluid), `../ring_added_mass_mwp/ringAddedMass_results.csv` (L3 = mesh
factor 4, 100 steps per period, high-order solid).

The Turek-Hron FSI1 values are those of the cubic-solid study with solids4foam 2134edf0d
(1x, 2x, 4x; Table `tab:fsi1_ho`); the four-level standard-solid rows come from an earlier
build (a421f063d, zero-gradient interface pressure) and must not be combined with them.
The Turek-Hron FSI3 values are those of L3 of the v2 Gmsh family with the full interface pressure
condition (solids4foam 482fa4623; `../hronturek_fsi3_gmsh_v2/`, Table `tab:hronturek_gmsh`). The FSI3
reference is category B (uncertainty about 0.3%, 0.6% for the drag amplitude), except for the
frequency, which only Featflow gives (category C). The Turek-Hron FSI2 values are those of L3 of the v2 Gmsh family
with the full interface pressure condition (solids4foam 482fa4623), over the last five full periods
before t = 16 s; no QoI has an order near 2, so there are no Richardson values, and the GCIs of the
frequency, drag mean and lift amplitude are provisional (`../hronturek_fsi2_gmsh_v2/`, Table
`tab:hronturek_fsi2`). The cavity reference is the SU2-CalculiX limit
(`../cavity_su2_calculix/`), with the FEniCSx limit as the second independent solution
(category B).

The partitioned manufactured-solution errors are those of the sin^4 variant at n = 128
(Table `tab:mms_fsi`): Aitken from `../mms_fsi/study_2026-12/results/errors.csv`, and
Robin-Neumann with the full interface pressure condition, its viscous term evaluated at the
interface faces (solids4foam PR #860). The cavity, blob, Womersley and Robin-Neumann
manufactured-solution values come from reruns with that build; their raw data are still to be
added to paper-data.

The Mok reference is category C: the Kratos solution on 128^2 (openings fixed, zero gradient of both
velocity components at the outlet, dt = 0.0125 s). Its sequence is not asymptotic, so nothing is
extrapolated; the GCIs of the trough and mean are provisional. The present values are in
`../mok_valid_mesh/`, those of the tube in `../3dtube_final/`, of the beam in `../beam_final/` and of
the Hessenthaler flap in `../hessenthaler_final/`.

The exact fields of the manufactured solution are not tabulated: they are evaluated
by `../mms_fsi/derive/generated/mmsFsiExact.H` (Appendix C of the paper).
