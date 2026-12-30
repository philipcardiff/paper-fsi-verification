# Beam in cross-flow: coupling-tolerance and time-step checks (Appendix `app:beam`)

L1 and L2 of `../beam_final/` (corrected inflow, same build and settings, same initial rigid-plate
flow) to t = 12 s, compared over t = 11.5-12 s with the reported runs (`L1_fd`, `L2_fd`).

- `tol4`: coupling tolerance 1e-4, floor 1e-11 m. `tol7`: 1e-7, floor 1e-14 m, with tighter fluid,
  mesh-motion, outer-loop and solid tolerances. `dt2`: time step halved (0.003125 s).
- `qoi_windows.txt`: window means; `beam_checks.py` prints `summary.txt` from it.
- `coupling.csv`: coupling iterations and residuals; no step reached the limit.
- `L2_step_alternation.txt`: alternation (oe) of the forces between successive steps, L1 and L2.
- `mk_check.py`: set-up of the checks from a reported case.
