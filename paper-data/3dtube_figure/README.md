# 3-D pressure-pulse tube, perspective figure (`figures/3dtube-3d.pdf`, `fig:3dtube_3d`)

Source run: the paper's level-1 case with the St Venant–Kirchhoff wall (the L1 of
`../3dtube_stvk/`: `robin_backward_mesh1` of the 3dTube mesh study, corrected
meshes, Robin-Neumann, backward, Delta t = 2.5e-5 s, `StVenantKirchhoffElastic`
with `nonLinearGeometryTotalLagrangianTotalDisplacement`), rerun on UCD Sonic to
t = 5 ms with fields written every 1 ms (Slurm job 1233451, 4 ranks, build
s4f-671bso `64896b0a5`, OpenFOAM v2512; the prepared case of job 1192830 with only
`endTime` and `writeInterval` changed; its point-A history is identical to that of
job 1192830 to 5 ms) and reconstructed on the Mac (`reconstructPar -region
fluid/solid`). Raw data: `sonic:$SCRATCH/tube_stvk/L1stvk_fig/`.
Until 30 Nov 2026 the figure showed the Hookean (`linearElastic`) L1; the radial
peak at 5 ms is 0.147 mm with the StVK wall (Hookean: 0.149 mm), and the views,
colour maps and ranges are unchanged.

Pipeline (ParaView 6.1.1 `pvbatch` for 1-2, matplotlib for 3):

1. `extract.py CASE.foam INIT.foam OUTDIR [--time 0.005] [--rho 1000]`
   writes, on the undeformed geometry (mm; committed in `data/`):
   fluid `symmetry-y`, `symmetry-x`, `inlet`, `outlet` patches with `p` (Pa,
   rho times the kinematic pressure) and `disp` (fluid mesh motion, mm), and
   the solid `outer-wall`, symmetry, inlet and outlet patches with `disp`
   (`D`, mm) and `ur` (radial displacement, mm). `INIT.foam` is a stub in a
   directory with links to the case's `constant/` and `system/` only, so that
   the reader returns the initial fluid mesh (it does not list the case's `0`
   directory).
2. `render.py DATADIR render.png --width 3600 --height 1400` warps wall and
   fluid mesh by ten times their displacement (`--scale`), colours the fluid
   faces by p (viridis, 0-1500 Pa, unlit) and the wall by u_r (Oranges,
   0-0.16 mm), and writes `render.json` with label anchor points. The quarter
   (x, y >= 0) is drawn mirrored about y = 0 and seen from +y, so the flow
   runs left to right; only the plane y = 0 is visible from any viewpoint
   that also shows the outer wall.
3. `fig.py [--render render.png] --out <repo>/figures/3dtube-3d.pdf` adds the
   labels, axis triad and both colour bars in the paper style (`../figstyle`).

Rebuild from the committed data:

    PV=/Applications/ParaView-6.1.1.app/Contents/bin/pvbatch
    $PV render.py data render.png --width 3600 --height 1400
    python3 fig.py --out ../../figures/3dtube-3d.pdf
