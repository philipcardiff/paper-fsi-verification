# Archive: material removed from the manuscript (JFS revision, workstream W2)

Material taken out of the manuscript during the length reduction, kept for the
technical report and data package of the archive record. None of these files is
part of the LaTeX build. The `.tex` files are verbatim copies of the manuscript
files at commit `fcfbf14` (main, 8 Dec 2026); their labels and cross-references
refer to that version.

| File | Content | Replaced in the manuscript by |
|---|---|---|
| `numerical_methods_detail.tex` | previous Sec. 3: per-case scheme lists, Algorithm 1, case-by-case interface pressure conditions, boundary non-orthogonality discussion, toolchain | shortened `sectionNumericalModel.tex`; per-case settings in `tab:provenance` |
| `lessons_detail.tex` | previous App. D: evidence histories of every lesson, intermediate numbers, the QM-without-treatments table (`tab:mms_fsi_qm`) and the MMS pressure-error figure (`fig:mms_fsi`) | lessons tables `tab:defects`, `tab:lessons_solid`, `tab:lessons_coupling` and short mathematical notes |
| `ring_independent_detail.tex` | previous App. B: FEBio compressibility/regulariser sweeps, graded-mesh ladder, reconstructed interface mechanics, three FEBio figures, SU2–CalculiX detail | shortened `appendixRing.tex` |
| `beam_detail.tex` | previous App. A: same-lineage calculation, build and interpolation-weight argument, full Kratos comparison, costs | shortened `appendixBeam.tex` |
| `provenance_detail.tex` | previous App. F: per-result provenance table (with job numbers), full cost table, driver-property table | configuration table `tab:provenance`, summary `tab:cost` |
| `provenance.csv` | one row per case and sequence: class, build, interface pressure, coupling test, tolerances, limits, fix exposure (P present, A absent, I irrelevant), covering checks, released-tutorial status | – |
| `cost.csv` | recorded cost per run or study (wall time, ranks, platform, jobs) | – |
| `driver_properties.csv` | reproducibility properties of each verification driver | – |

Entries marked "pending", "to be confirmed" or "not located" in the CSV files
mirror the `\hl{...}` markers in the manuscript and must be updated with them.
