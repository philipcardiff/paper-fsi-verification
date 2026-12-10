# COMSOL solution of the flexible-bottom cavity

Contributed by Emad Tandis (Aston University); taken from his pull request #189 (branch `AnsysResults` of his fork), files `ComsolResults/cavityFlexibleBottom-p1-p1.csv` and `-p2-p2.csv`. Problem definition as in the paper (parabolic inflow, St Venant–Kirchhoff plate in plane strain).

| File | Elements | Levels (mesh spacing, m) |
|---|---|---|
| `cavityFlexibleBottom-p1-p1.csv` | P1–P1 (equal-order) fluid | 0.1, 0.05, 0.025, 0.0125, 0.00625 |
| `cavityFlexibleBottom-p2-p2.csv` | P2–P2 fluid | 0.1, 0.05, 0.025, 0.0125 |

Columns: `mesh` (spacing, m), `Ux`, `Uy` (steady displacement of point A = (4, 0) on the top, wetted surface of the plate, undeformed coordinates; m), `Fx`, `Fy` (steady interface force per unit depth, N/m).

Force integration (contributor, issue #88): over the top (wetted) boundary of the plate including its ends; pressure plus viscous traction; COMSOL reports a force per unit area, multiplied by the plate length (4 m); evaluated on the **undeformed** configuration. The plate sags by about 0.24 m over 4 m, so the deformed wetted boundary is about 1 % longer than the undeformed one, which is consistent with Fy being about 1.1 % below the other solutions; a deformed-configuration value has been requested but is not available.

Line endings were converted from CRLF to LF; values unchanged.
