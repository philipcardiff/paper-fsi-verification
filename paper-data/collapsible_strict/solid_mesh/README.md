# Collapsible channel: contribution of the solid discretisation

Inputs: runs of the data archive with only the named entries changed (`setup_cases.py`). OpenFOAM v2512, GCC 11.5 `-O3`, UCD Sonic. solids4foam `dd2c53ae3`. Fluid level L1, Robin-Neumann, with the settings of `../`. The wall has 80, 160, 320 or 640 cells
along its length and 8 through its thickness, with the cubic high-order solid or a linear reconstruction, at dt = 1/160 s (reported)
and, for three of them, 1/40 s. The cubic 160x8 histories are `../F1.dat` and `../F1_dt40.dat`.

**Definition:** the largest difference for t <= 1.5 s of the wall-midpoint history from that with the cubic 640x8 wall, as a percentage
of the peak of the reference (0.216 m).

| File | Content |
|---|---|
| `coll_solid.csv` | contributions and first troughs (`solid_contribution.py`) |
| `histories/` | wall-midpoint histories; `highOrder`: cubic |
| `static_study.csv` | the wall alone under 200 Pa in 20 steps, against the oomph-lib beam (study `static` of the verification driver) |
| `audit.csv` | coupling audit from the solver logs |

With 80 cells the interface faces match, and the data are mapped directly instead of with AMI. Every step converged.
The coupling tolerance of 1e-4 changes the history by about 0.016% (measured on L3), so the 0.012% of the 320x8 wall is not resolved.
