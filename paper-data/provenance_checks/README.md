# Covering checks of the provenance tables

Data behind the check values quoted in `tab:provenance` and `tab:provenance2` that are not part of
a result sequence. `python3 check_values.py` recomputes them. All runs use OpenFOAM v2512 on UCD
Sonic (GCC 11.5 `-O3`) unless stated. "Wall-cell" is the form of the viscous term of the full
interface pressure condition of solids4foam PR #777, taken from the momentum operator in the wall
cells; "wall-face" is the form of PR #860, evaluated at the interface faces. "Acc." is the
acceleration-only condition.

| File | Content | Set-up |
|---|---|---|
| `ring_flux_treatment.csv` | displacement of two points of the interface with the gradient mean removed and with the flux treatment | ring, IQN-ILS, `movingWallPressure` on the interface; 576 fluid and 192 solid cells, dt = 0.035 s, t = 0-1.4 s; Apple Clang, macOS; the two builds of the PR #777 branch before and after the change of treatment |
| `collapsible_viscous_term_wallcell.csv` | wall-midpoint u_y with zero gradient, acc. and full condition (IQN-ILS) and acc. and full condition (Robin-Neumann) | 3 200 fluid cells, dt = 0.025 s, t = 0-3.5 s; `7a2f0a63e` with the PR #777 branch |
| `collapsible_viscous_term_wallface.csv` | the same without the zero-gradient run | as above; `62860e03f` |
| `collapsible_tolerances.csv` | wall-midpoint u_y with the all-measure test at 1e-4 and 1e-5, then with the Robin tolerances, the solid Newton tolerances and the fluid solver tolerances tightened 10 to 100 times | L3, dt = 0.00625 s, Robin-Neumann, acc. condition; `0fcb7307c` |
| `fsi3_l1_viscous_term/` | point-A displacement and force histories (`history_*.csv.xz`; force on the mesh depth of 0.015 m) and the QoIs over the last two periods (`qoi.csv`, from `../hronturek_fsi2_gmsh/scripts/ht_coupled_analysis.py`); `orig` is the uninterrupted L1 run | FSI3 Gmsh L1 of the earlier family, restarted at t = 5.5 s and run to 6.05 s on 8 ranks; `9e6d1bfb2` with the PR #777 change, wall-cell term off and on |
| `fsi3_l1_sharp_edge.csv` | QoIs with and without the one-sided viscous term at sharp edges (L2: `../hronturek_fsi3_gmsh_v2/l2_ab/`) | FSI3 L1 of the final family; `482fa4623`, and the same with the one-sided term added |
| `tube3d_viscous_term.csv` | displacement of point A, acc. and full condition, both couplings | 3-D tube, 16 000 fluid cells, dt = 2.5e-5 s, t = 0-20 ms; `62860e03f` |
| `tube3d_tolerances/` | QoIs, point-A histories and axis-pressure probes of L1 and L2 with the reported tolerances (`base`) and with every tolerance tightened (`tight`): coupling 1e-6 to 1e-8; fluid linear solvers relTol 1e-3 to 1e-6 and pressure tolerance 1e-6 to 1e-9; outer-loop residual control 1e-5 to 1e-7; solid Newton 1e-6 to 1e-9 with linear tolerance 1e-8. `tighten_driver.py` applies the change to the verification driver | St Venant-Kirchhoff wall, Robin-Neumann, acc. condition; same build (`64896b0a5`), meshes, time steps and ranks (4 and 16) as `../3dtube_stvk/`; the `base` runs are the reported ones |
| `rn_dn_acceleration.csv` | relative difference of the solid displacement between Dirichlet-Neumann and Robin-Neumann coupling, both with the full interface pressure condition | manufactured solution, sin^4 variant; solids4foam `dd2c53ae3`, OpenFOAM v2512, macOS, serial |
| `beam_viscous_term.csv` | streamwise tip displacement with zero gradient and with the full condition | 14 592 cells (`x1`) and the same mesh refined by 2 (`x2`, 116 736 cells); dt = 0.05 s, t = 1 s; `62860e03f` |
| `beam_coupling_limit.csv` | steps at the coupling iteration limit in the logs of the runs of `../beam_richter/`, with the relative (r1) and total (r2) residual measures at those steps | the solver message "FSI coupling did not converge after N outer corrections" was counted; MeluXina, GCC 13.3, OpenFOAM v2412 |
| `blob_coupling_tolerance.csv` | QoIs of L1-L4 with coupling tolerances 1e-8 and 1e-6 | full condition, wall-cell form; `0fcb7307c` |

Limits of these checks:

- **Ring.** One coarse mesh and less than one period. The largest difference is 2.6e-6 of the peak
  of u_x and 2.7e-6 of that of u_y. It is a difference of displacement histories, not of the
  frequencies of `tab:ring`; for those, see `../full_pressure_reruns/ring/`.
- **Collapsible channel, viscous term.** The tabulated IQN-ILS runs use a zero gradient, from which
  the full condition differs by 0.19% of the peak; the 0.10% is the change from the acc. condition.
  With the wall-face form it is 0.06%. The Robin-Neumann change of 0.78% with the wall-cell form
  falls to 0.0045% with the wall-face form.
- **Collapsible channel, tolerances.** The run with every tolerance tightened was made twice with the
  same inputs and build. `run1` drifts from the others by up to 0.99% of the peak; `run2` agrees with
  them to 0.016%. The cause of the irreproducible run is not known, and it is not included in the
  quoted 0.016%.
- **FSI3, viscous term.** The largest change of an amplitude is 0.22% (drag). The mean lift, which is
  1.6% of the lift amplitude, changes by 1.6% of itself, or 0.03% of the amplitude. The wall-cell form
  was used; the wall-face form was not compared with the acc. condition on this mesh.
- **3-D tube, tolerances.** Displacements are written to six digits, which limits the comparison to
  about 6e-7 of the peak. On L1 nothing changes beyond about 1e-5. On L2 the wall QoIs change by at
  most 6e-6 (3e-5 for the time of the peak), but the axis pressure changes by up to 0.5% of the inlet
  pressure and the averaged `c_p` by -0.037%; the 0.4 ms average does not remove this. Which tolerance
  causes it was not investigated. The base and tight runs used different processor models. L3 and L4
  were not tested.
- **Robin-Neumann against Dirichlet-Neumann.** The gap comes from the wall acceleration in the pressure
  condition: from the solid displacement in Robin-Neumann, from the motion of the fluid interface in
  Dirichlet-Neumann coupling. For n = 64 and 128 the Dirichlet-Neumann run is represented by a
  Robin-Neumann run that uses the Dirichlet-Neumann acceleration; the two agree to 2e-9 at n = 64. With
  the same acceleration in both, the gap at n = 16 falls with the tolerance to 2.6e-10 at 1e-10; with
  the two accelerations it stays at 5.2e-4.
- **Beam.** The limit is reached only late in the runs, near the steady state, where r1 compares
  round-off with round-off: r2 is below 1e-9 at every such step with the corrected inflow.
