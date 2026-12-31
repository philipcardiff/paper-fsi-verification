# COMSOL solution of the flexible-bottom cavity

Contributed by Emad Tandis (Aston University); taken from his pull request #189 (branch `AnsysResults` of his fork), files `ComsolResults/cavityFlexibleBottom-p1-p1.csv` and `-p2-p2.csv`. Problem definition as in the paper (parabolic inflow, St Venant–Kirchhoff plate in plane strain).

| File | Elements | Levels (mesh spacing, m) |
|---|---|---|
| `cavityFlexibleBottom-p1-p1.csv` | P1–P1 (equal-order) fluid | 0.1, 0.05, 0.025, 0.0125, 0.00625 |
| `cavityFlexibleBottom-p2-p2.csv` | P2–P2 fluid | 0.1, 0.05, 0.025, 0.0125 |

Columns: `mesh` (spacing, m), `Ux`, `Uy` (steady displacement of point A = (4, 0) on the top, wetted surface of the plate, undeformed coordinates; m), `Fx`, `Fy` (steady interface force per unit depth, N/m).

Force integration (contributor, issue #88; commit `972753a79` of the contributor's fork, 14 December 2026): pressure plus viscous traction integrated over the wetted boundary of the plate, on the **deformed** configuration. Outlet: COMSOL's default pressure outlet, which is traction free; the benchmark prescribes p = 0 with a zero normal velocity gradient. With COMSOL's normal-flow outlet, which is closer to it, the contributor reports a single value, Fy = -5.257 N/m; a mesh sequence with that outlet is not available.

Line endings were converted from CRLF to LF; values unchanged.
