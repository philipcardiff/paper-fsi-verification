# Mok lid-driven cavity: final mesh series

**The paper takes its values from `../mok_valid_mesh/`.** The results below are earlier ones, kept for the record.

Data behind the solids4foam columns of `tab:mok`, the solids4foam rows of `tab:refvals_mok`, and
panel (b) and the solids4foam curve of panel (a) of `fig:mok_refs`.

- **Case:** solids4foam tutorial `mokLidDrivenCavity`, uniform n^2 fluid meshes, n = 16, 32, 64, 96
  and 128, with dt = 0.2, 0.1, 0.05, 0.025 and 0.025 s, to t = 70 s; membrane of n x 8 high-order
  solid cells.
- **Build:** solids4foam commit 62860e03f, OpenFOAM v2512, UCD Sonic.
- **Fluid mesh motion:** `displacementLaplacian`, uniform diffusivity,
  `laplacian(diffusivity,cellDisplacement) Gauss linear uncorrected`.
- **Coupling:** IQN-ILS, `couplingReuse 5`, all-measure test at 1e-5, `nOuterCorr` 50 (128^2: 100);
  full interface pressure condition.
- **Fluid:** up to 100 relaxed PIMPLE outer correctors with residual control.
- **Ranks:** 1 (and 2), 2, 4, 6 and 8 on 16^2-128^2. On 16^2, 1 and 2 ranks agree to 3e-6 m.

| File | Content |
|---|---|
| `results.csv` | per run: peak, trough and mean of the membrane-midpoint u_y over t = 20-70 s (m), coupling iterations per step (mean, maximum and the time of the maximum), steps with more than 12 and with 20 or more iterations, steps not meeting both residual measures, fluid solves reaching the corrector limit |
| `history_n<N>[_serial,_2ranks].csv` | membrane-midpoint u_y history (t in s, u_y in m) |
| `coupling_n<N>[_serial,_2ranks].csv` | one row per step: coupling iterations, last r1 and r2, fluid solves reaching the corrector limit |
| `figure_statistics.csv` | statistics plotted in `fig:mok_refs`(b), printed by `../figure_scripts/mok_figure.py` |
| `meshquality/` | checkMesh summary every 5 s (non-orthogonality, skewness, smallest cell volume, incorrectly oriented faces) and the mesh drift per 5 s |
| `inputs/<run>/` | case dictionaries and the job script of each run (the run directory is replaced by `<base>`) |

The figure is regenerated with

    python3 paper-data/figure_scripts/mok_figure.py $TUT/mokLidDrivenCavity/verification/reference \
        paper-data/mok_final figures/verification/mokLidDrivenCavity_study.pdf

where `$TUT` is the solids4foam `tutorials/fluidSolidInteraction` directory; the 16^2 points use
the serial run.

On 128^2, checkMesh reports two incorrectly oriented wall faces at the lower corners of the openings
from t = 15 s; all cell volumes stay positive. Their effect on the QoIs was not measured.

The sensitivity statements of the paper (time step, interface pressure condition, tolerances,
coupling algorithm, solid model, either- against all-measure test) were measured with the earlier
set-up, in which the mesh equation was solved for the motion velocity (`../mok_coupling_test/`).
