# 3-D tube: BDF1 against BDF2

Inputs: runs of the data archive with only the named entries changed (`setup_cases.py`). OpenFOAM v2512, GCC 11.5 `-O3`, UCD Sonic. solids4foam `5456df797`. The runs are those of `../`, with the time scheme and the time step changed: L1 and L2 of the quarter
tube, and `W3` and `W4` (the cell sizes of L3 and L4) of the wedge. Names: mesh, scheme, time step in s. `hooke`: Hookean wall, for
the comparison with Kratos (`../../kratos_3dtube/`).

| File | Content |
|---|---|
| `quarter_tube_qoi.csv`, `wedge_qoi.csv` | QoIs at point A (`extract_quarter_tube.py`; `../../3dtube_axisymmetric/scripts/post_axi.py`) |
| `histories/` | displacement histories |
| `summary.txt` | changes, share of the published gap, differences from the published values, orders (`compare.py`) |
| `audit.csv` | coupling audit from the solver logs |

**Share of the gap:** the drop of the peak from BDF2 to BDF1, both at 1e-4 s, over the published gap. The gap is the BDF2 peak (our
L4, or Tukovic et al. 2018) minus the published BDF1 peak. The published curves are read to about 0.003 mm, 8% of the gap.

**Accepted steps:** no step reached the limit. One step of `W4_bdf2_1e-4` was accepted as stalled, with a flux residual of 1.29e-5
against 1e-5.
