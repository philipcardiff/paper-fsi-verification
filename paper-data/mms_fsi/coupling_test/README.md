# Coupling test on the manufactured FSI solution

Either-measure test, min(r1, r2), against all-measure test, max(r1, r2), at tolerances 1e-3 to 1e-6, with Aitken, IQN-ILS and Robin-Neumann coupling, on n = 64 with time steps 0.005 and 6.25e-4 (t = 0 to 0.4). All other settings are those of `../study_standard/`. solids4foam `dd2c53ae3` (IQN-ILS: `0f36ec601`), OpenFOAM v2512.

- `tables.md`: L2 errors at t = 0.4, root mean square over 0.2 < t <= 0.4, iterations and accepted residuals.
- `runs.csv`: one row per run. `steps.csv.gz`: residuals of every step. `fdiff.csv`: field differences from the reference (all-measure at 1e-8 for dt = 0.005 and at 1e-6 for dt = 6.25e-4).
- `tight_history.txt`: check of the reference at the small time step.
- Two either-measure runs (1e-3, dt = 6.25e-4) stopped with inverted solid cells.

The scripts are kept as a record; replace `RUNS_ROOT` by the folder that holds the runs.
