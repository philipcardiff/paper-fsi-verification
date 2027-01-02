# Ring: coupling-tolerance sweep (Table `tab:tol_sweeps`)

Inputs: runs of the data archive with only the named entries changed (`setup_cases.py`). OpenFOAM v2512, GCC 11.5 `-O3`, UCD Sonic. solids4foam `5456df797`. Strong level, L2, 100 steps per period, high-order solid, with the settings of
`../../ring_added_mass_final/`. The Robin-Neumann pressure and flux tolerances are both ten times the coupling tolerance, as in the
reported runs.

| File | Content |
|---|---|
| `ring_tolerance.csv` | frequency, ratio error and iterations (`frequency.py`) |
| `histories/` | displacements of the two monitored points and iterations of every step. `iqn`: IQN-ILS; `rn`: Robin-Neumann |
| `audit.csv` | coupling audit from the solver logs |

**Iterations:** the table and `histories/` leave out the first iteration of each step; `its_mean` in `audit.csv` includes it.

**Accepted steps:** no step reached the limit. Robin-Neumann at 1e-8 accepted its first step as stalled, at twice the tolerance (2.0e-8).
