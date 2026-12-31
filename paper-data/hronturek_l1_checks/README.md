# Turek-Hron FSI2 and FSI3, level L1: iterative, temporal and formulation checks

Base runs ("rep"): the reported L1 runs of `../hronturek_fsi2_gmsh_v2/` and
`../hronturek_fsi3_gmsh_v2/` (solids4foam `482fa4623`, OpenFOAM v2512, GCC 11.5, UCD Sonic,
24 ranks). QoIs over the last five full u_y periods before t = 16 s (FSI2) and 6 s (FSI3).

| Name | Change |
|---|---|
| `tol` | coupling tolerance 1e-7 instead of 1e-6, at most 100 iterations (steps at the limit: FSI2 2, FSI3 1) |
| `dt` | FSI2: time step halved (2e-4 s) |
| `half`, `ctl` | FSI3: time step halved (1e-4 s) from the t = 4 s state of L1, with the earlier time levels interpolated (`half_step_state.py`), and a run at the original step from the same state. With the halved step from t = 0 the first coupled step after the release of the flag does not converge |
| `new` | build `5456df797`: viscous term of the interface pressure condition fitted on one side of a sharp edge, and fluid outer correctors iterated to velocity and pressure residuals of 1e-7 |
| `L1f45` | FSI3: only the one-sided fits |

## Files

- `checks_tables.csv`: change of every QoI, against the L2-to-L3 change and the period-to-period
  spread (`scripts/checks_analysis.py`); `fsi2_checks.csv`, `fsi3_checks.csv`: the QoIs.
- `fsi2_compare.csv`, `fsi3_compare.csv`: `new` against the reported L1 (`scripts/compare_L1.py`);
  QoIs in `fsi2.csv`, `fsi3.csv`.
- `fsi3_tol_compare.csv`, `fsi3_tol.csv`: the FSI3 tolerance check over eight windows.
- `fsi2_coupling.csv`, `fsi3_coupling.csv`: coupling iterations of `new` and the reported runs.
- `transient_per_period.txt`: half step against `ctl`, per period (`scripts/transient.py`).
- `audit.txt`, `audit_optionA.txt`: corrector counts, limits reached and job records.

The scripts read the run directories, which are not copied; the relative paths at their top, and
the `case` column of the tables, name them. The mean of u_y, not tabulated in the paper, changes by
at most 0.34% (FSI3, halved time step), a quarter of its L2-to-L3 change; the lift mean is close to
zero and is not compared in per cent.
