#!/bin/bash
# Regenerate the gmsh_v2 family (L1-L3, fluid + solid) into <outdir>/L{1,2,3}/{fluid,solid}.
#   source <OpenFOAM v2512 bashrc>; scripts/make_family.sh <outdir>
# Gmsh 4.11.1 (GMSH env variable or PATH). Generator: generator/fsi3_gmsh_mesh.py =
# solids4foam development 0fcb7307c tutorials/fluidSolidInteraction/TurekHron2006/verification/gmsh/.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${1:?outdir}
W=1.252151294704713          # wall-strip layer counts anchored to L1: 8, 11, 16
"$HERE/make_level.sh" 1 0.0003            62  368 24 "$OUT/L1" --w-ratio $W
"$HERE/make_level.sh" 2 0.000212132034356 88  520 34 "$OUT/L2" --w-ratio $W
"$HERE/make_level.sh" 3 0.00015           124 736 48 "$OUT/L3" --w-ratio $W
