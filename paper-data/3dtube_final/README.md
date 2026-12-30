# 3-D pressure-pulse tube (Section `sec:3dtube`)

Data behind `tab:3dtube`, `fig:3dtube_histories`, the checks listed below them, `tab:refvals_3dtube`
and the tube entries of Section 6. The comparison with BDF1 is in
`../3dtube_level3_findings.md` and `../kratos_3dtube/`.

solids4foam `5456df797`, OpenFOAM v2512, GCC 11.5 `-O3`, UCD Sonic. St Venant-Kirchhoff wall,
Robin-Neumann coupling, full interface pressure condition, all-measure coupling test at 1e-6,
BDF2, deformed traction area from the surface gradient, mesh-motion diffusivity
`quadratic inverseFaceDistance` (tolerance 1e-9, absolute).

## Runs

`quarter_tube/`: `L1F0`-`L4F0`, the reported levels (dt = 2.5e-5, 1.25e-5, 6.25e-6, 3.125e-6 s);
`L1F0h`-`L3F0h`, time step halved; `L1IQ`, `L2IQ`, IQN-ILS; `L1FT`, `L2FT`, all tolerances tightened.

`wedge/` (1 degree, one cell thick):

| Run | Meaning |
|---|---|
| `W1`-`W5` | radial and axial cell sizes and time steps of L1-L4, and one level finer |
| `M<mesh>d<n>` | mesh of level `<mesh>` with the time step of level `<n>` |
| `W2inst`, `W3inst` | instantaneous switch-off of the inlet pressure |
| `W2smooth`, `W3smooth`, `W3smooth2` | rise smoothed over 0.6 ms; `smooth2`: switch-off smoothed too |
| `W3euler` | BDF1 |
| `W4hooke` | Hookean wall |

Each run has `qoi.csv` (point-A QoIs, arrivals, coupling iterations) and `axis_pressure.p.xz`
(kinematic pressure at the nine axis probes); L1-L4 also `pointA.csv` (histories); wedge runs
`axi_settings.json`.

Every step of L1-L4 met every coupling criterion. On the wedge one step of W2, three of W4 and one
of W5 were accepted slightly above one (r1 at most 1.85e-6 against 1e-6, Robin flux residual at most
1.43e-5 against 1e-5).

## Scripts (`scripts/`) and tables (`tables/`)

`cp_averaged.py`, `make_case.py` and the QoI extraction are those of `../3dtube_axisymmetric/scripts/`.

| Script | Output |
|---|---|
| `table.py` | `tables/qoi.txt`: QoIs, changes, orders, differences between runs. Extrapolated values printed there do not all meet the rules of the paper |
| `linear_tube.py` | separate linear model: axisymmetric elastic wall (finite elements), inviscid incompressible fluid, clamped ends, modes integrated exactly in time |
| `osc_table.py`, `band.py` | `tables/oscillation.txt`: axis-pressure oscillation of the wedge runs and of the linear model |
| `band3d.py` | `tables/oscillation_quarter_tube.txt`: the same for the quarter tube |
| `dispersion.py` | `tables/dispersion.txt`: through-thickness branches of the fluid-filled tube |
| `mk_axi.py`, `mk_tube.py`, `mk_iqn.py`, `motiontol.py`, `fd.sh` | case set-up from the solids4foam `3dTube` tutorial |

The linear model needs scipy; its modes (62 MB) are not archived:

    python3 scripts/linear_tube.py 160 4 16 linear.npz
    python3 scripts/band.py > tables/oscillation.txt

The figure is drawn by `../3dtube_stvk/figure/tube_histories_figure.py`.
