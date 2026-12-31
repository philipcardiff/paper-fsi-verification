# Turek–Hron FSI3 on the v2 Gmsh family: final L1–L3 sequence

**L1 checks used in the paper** (coupling tolerance, time step, sharp-edge evaluation and fluid
correctors, with this build and these settings): `../hronturek_l1_checks/`.

Data behind `tab:hronturek_gmsh`, `fig:fsi3_histories` and `tab:refvals_fsi3`. These results replace
the earlier FSI3 sequence in `../hronturek_fsi3_gmsh/`, which is kept as history (it holds the L1
coupling-tolerance, time-step and Robin–Neumann checks of the earlier build).

- **Case:** solids4foam tutorial `TurekHron2006`, FSI3, on the v2 Gmsh family L1–L3 (96 712,
  191 266 and 381 514 fluid cells; effective ratio r = 1.409), dt = 2e-4, 1.41421e-4 and 1e-4 s
  (scaled), to t = 6.2 s; inflow imposed impulsively at t = 0, flag rigid to t = 2 s.
- **Build:** solids4foam `482fa4623` (an earlier head of PR #860), OpenFOAM v2512. L1 and L2 on
  UCD Sonic (GCC 11.5, 24 and 32 ranks), L3 on MeluXina (GCC 13.3, 48 ranks).
- **Interface pressure:** full condition (acceleration and viscous terms), viscous term evaluated
  at the interface faces without the later sharp-edge filter; deformed traction area evaluated at
  the faces (#756).
- **Coupling:** IQN-ILS, all-measure test at 1e-6, at most 50 iterations per step, secant
  information of the last five steps reused. No step reached the limit or was accepted above the
  tolerance.
- **L3 run:** two segments. The first ran the rigid phase to t = 2 s and stopped at the first
  coupled step (solid linear solver not converged); the second restarted from the t = 2 s state
  with unchanged settings, so the whole coupled phase is one run. Wall time 3.7 h + 135.2 h on 48
  ranks. L1 and L2 are single segments (248 and 854 core-hours); the three levels used about
  7.8e3 core-hours on the ranks used.

QoIs: over the last five full u_y periods before t = 6 s, the mean (max+min)/2 and the amplitude
(max−min)/2 per period, averaged; frequency of u_y; drag and lift on cylinder + flag per unit depth.

## Files

| File | Content |
|---|---|
| `fsi3_g123.csv`, `fsi3_g123.json` | per level: QoIs, per-period spreads, flag-only forces and coupling statistics (output of the paper's `ht_coupled_analysis.py`; lengths in m, forces in N/m) |
| `fsi3_orders.csv` | successive changes, observed orders, provisional GCIs and differences from Failer & Richter (2020) and Featflow (`compute_orders_fsi3.py fsi3_g123.csv`) |
| `fsi3_compare_l123.csv` | the same changes over eight five-period windows ending between 4.55 and 5.83 s (ranges), the largest period-to-period spread, and the differences from the earlier family and the references (`compare_l123_fsi3.py`) |
| `fsi3_windows.json` | per-window statistics behind `fsi3_compare_l123.csv` |
| `fsi3_coupling_l123.csv` | per level: coupled steps, mean and maximum iterations per step, steps at the limit, steps accepted above the tolerance, residual at acceptance |
| `fr2020_table4_changes.csv` | level and time-step changes of the Failer & Richter (2020) sequence (their Table 4), the basis of the reference uncertainty |
| `histories/fsi3_gmsh_L{1,2,3}_histories.csv` | `t_s, ux_m, uy_m, drag_N_per_m, lift_N_per_m`, every time step, t = 4.5–6 s (2 MB in total) |
| `l2_ab/l2_decomposition.csv` | L2 decomposition of the change from the earlier family: sharp-edge filter (run A), code and settings (run B: earlier L2 mesh, this build), mesh (this L2 minus run B), with ranges over four windows and the platform resolution |
| `l2_ab/l2ab.csv`, `l2_ab/l2ab.json` | QoIs of runs A and B and of the two L2 runs they are compared with (the path of the earlier run is replaced by `<old-results>`) |
| `l2_ab/platform_check.txt` | MeluXina against Sonic on the unchanged L2 case over two periods from a common state |
| `mesh_family/` | generator, scripts and per-level statistics of the v2 mesh family (below) |

The figure is drawn with the script of the earlier sequence:

    cd paper-data/hronturek_fsi3_gmsh/figure
    python3 fsi3_histories_figure.py --data-dir ../../hronturek_fsi3_gmsh_v2/histories \
        --out ../../../figures/fsi3_gmsh_histories.pdf

## L2 decomposition (`l2_ab/`)

Runs A and B used 32 ranks each on MeluXina. On L2 the u_x mean of this family differs from that of
the earlier family by +0.59%: +0.51% from the mesh and +0.09% from the code and settings. Of the
mesh part, at most about half is the corner refinement; the rest comes from regenerating the
unstructured region, and exceeds the L2→L3 change of u_x (+0.15%). The sharp-edge filter changes
every QoI by at most 0.035% on L2 (0.06% on L1).

## Mesh family (`mesh_family/`)

Every mesh size, including the first fluid cell at the two flag-tip corners (0.300, 0.212 and
0.150 mm on L1–L3), scales by 1/√2 per level; wall-strip layer counts are 8, 11 and 16. The
unstructured region (Frontal-Delaunay + Blossom) is regenerated on each level. L1 is identical to
L1 of the earlier family. Solid: (62+368)×24, (88+520)×34 and (124+736)×48 cells.

The polyMesh tarballs (7, 15 and 30 MB) are not included. They are regenerated exactly with Gmsh
4.11.1 and OpenFOAM v2512:

    source <OpenFOAM v2512 bashrc>
    mesh_family/scripts/make_family.sh <outdir>     # writes <outdir>/L{1,2,3}/{fluid,solid}

| Level | Tarball md5 | fluid `points` md5 | solid `points` md5 |
|---|---|---|---|
| L1 | `6c070e49df77e94f5f8af43b869f910c` | `13890c5f7c5b4ca65093bcfd17dedc6d` | `7b7cd02b35857e4500102279fa605d96` |
| L2 | `99f82c94d45662c76e8beeb94ecce425` | `e36d49ef2c713084c8cf415c848251bd` | `0ac06304b8a1f7d9ae450b715fed0bc9` |
| L3 | `be0942fa900a943c527d96153391a11b` | `745607db84826055c9955e988b00a15c` | `ce058463e76efd5e5e9f1bf07b9ab083` |

`mesh_family/L*/` holds `mesh.geo` (the Gmsh input), `mesh_family.txt` (generator parameters),
`msh2d_stats.txt`, `gmsh_version.txt` and `polyMesh.md5` (every polyMesh file). The generator
(`mesh_family/generator/fsi3_gmsh_mesh.py`) is that of solids4foam development `0fcb7307c`, run
with `--tip-y1` scaled per level and `--w-ratio 1.252151294704713`. Other Gmsh versions may give
different meshes.
