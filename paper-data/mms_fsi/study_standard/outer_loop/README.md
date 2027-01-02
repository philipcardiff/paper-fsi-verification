# Manufactured solution: fluid outer loop, n = 64, dt = 0.005

Inputs: runs of the data archive with only the named entries changed (`setup_cases.py`). OpenFOAM v2512, GCC 11.5 `-O3`, UCD Sonic. solids4foam `dd2c53ae3`. The settings are those of the parent directory, with the tolerance of the residual control changed
(`rc1e-3` to `rc1e-7`) or one outer corrector without control (`o1`). `R`: Robin-Neumann; `A`: Aitken.

| File | Content |
|---|---|
| `mms.csv` | L2 errors at t = 0.4, coupling iterations and outer correctors (`errors.py <runs> mms.csv`) |
| `audit.csv` | coupling audit from the solver logs |

The errors for the five tolerances agree to 0.08% (Aitken) and 0.001% (Robin-Neumann). One corrector changes them by at most 0.052%.
Every step converged. IQN-ILS was not run. The `P` series in `../results/coupled_runs.txt` used another mesh-motion diffusivity.
