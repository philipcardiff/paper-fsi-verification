# FSI2 and FSI3: Newton solves of the pseudo-solid mesh motion

`mesh_motion_solve.txt`: residual ratio (last over first), reason of convergence and iterations of every solve, from the solver logs of
the reported runs (`mesh_motion_stats.py <log> ...`): FSI2 L1-L3 and FSI3 L1, L2. FSI3 L3 was not read. The iterations stop at a
relative residual or a relative step of 1e-3. The effect of this criterion on the QoIs was not measured.
