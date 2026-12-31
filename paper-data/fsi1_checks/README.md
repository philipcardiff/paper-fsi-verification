# Turek-Hron FSI1, cubic solid: pseudo-time step and coupling checks

solids4foam `2134edf0d`, OpenFOAM v2512, GCC 11.5, 8 ranks, UCD Sonic; case and settings of
`../fsi1_cubic/`, with one change each.

- **Pseudo-time step:** levels 1x and 2x from rest to t = 30 s at 0.0125 s (reported: 0.025 s).
  `histories/half1.csv`, `half2.csv`.
- **Coupling:** level 1x continued from the t = 30 s IQN-ILS state for 1 s at a time step of
  0.001 s, with IQN-ILS (`histories/iqn1.csv`) and with Robin-Neumann (`rn1.csv`; pressure and flux
  tolerances 1e-5). Both runs start from the same steady state, so the test shows that
  Robin-Neumann stays on it, not that it reaches it from rest.

`fsi1_checks.py` writes `fsi1_checks.txt` from the histories (tip displacement in m; force on the
cylinder and flag in N for the 0.015 m depth of the model).
`robin_last_iteration.csv`: the last coupling iteration of every Robin-Neumann step; `state` 1:
all criteria met, 2: accepted with a stalled pressure residual (33 of 1000 steps, at most 7.3e-5).
