#!/bin/bash
# Generate one level of the Turek-Hron Gmsh fluid family and its solid mesh.
#   make_level.sh <level> <tip_y1 [m]> <solid n1> <solid n2> <solid ny> <outdir> [extra generator options]
# Needs: Gmsh 4.11.1 (GMSH or PATH), OpenFOAM.com (gmshToFoam, checkMesh, blockMesh) sourced.
set -euo pipefail
L=$1; TIP=$2; N1=$3; N2=$4; NY=$5; OUT=$6; shift 6
HERE=$(cd "$(dirname "$0")/.." && pwd)
GEN=$HERE/generator
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
F=$OUT/fluid; S=$OUT/solid
rm -rf "$F" "$S"; mkdir -p "$F/system" "$S/system"
gmsh_exe=${GMSH:-$(command -v gmsh || echo /Applications/Gmsh.app/Contents/MacOS/gmsh)}
"$gmsh_exe" --version > "$F/gmsh_version.txt" 2>&1
( cd "$F" && GMSH=$gmsh_exe python3 "$GEN/fsi3_gmsh_mesh.py" --level "$L" --tip-y1 "$TIP" "$@" --out . > log.fsi3_gmsh_mesh 2>&1 )
( cd "$F" && python3 "$GEN/extrude_msh.py" mesh2d.msh mesh.msh --dz 0.015 > log.extrude_msh 2>&1 )
hdr='FoamFile { version 2.0; format ascii; class dictionary; object %s; }\n'
for d in "$F" "$S"; do
  printf "$hdr" controlDict > "$d/system/controlDict"
  printf 'application none;\nstartFrom startTime;\nstartTime 0;\nstopAt endTime;\nendTime 1;\ndeltaT 1;\nwriteControl timeStep;\nwriteInterval 1;\n' >> "$d/system/controlDict"
  printf "$hdr" fvSchemes > "$d/system/fvSchemes"
  printf 'ddtSchemes{default Euler;}\ngradSchemes{default Gauss linear;}\ndivSchemes{default none;}\nlaplacianSchemes{default Gauss linear corrected;}\ninterpolationSchemes{default linear;}\nsnGradSchemes{default corrected;}\n' >> "$d/system/fvSchemes"
  printf "$hdr" fvSolution > "$d/system/fvSolution"; echo 'solvers{}' >> "$d/system/fvSolution"
done
( cd "$F" && gmshToFoam mesh.msh > log.gmshToFoam 2>&1 )
python3 - "$F/constant/polyMesh/boundary" <<'PY'
import re, sys
p = sys.argv[1]; t = open(p).read()
t, n = re.subn(r"(frontAndBackPlanes\s*\{[^}]*?type\s+)\w+;", r"\1empty;", t)
assert n == 1, "frontAndBackPlanes not found"
t = re.sub(r"\s*physicalType\s+\w+;", "", t)
open(p, "w").write(t)
PY
( cd "$F" && checkMesh -noFunctionObjects > log.checkMesh 2>&1; checkMesh -noFunctionObjects -allGeometry > log.checkMesh.allGeometry 2>&1 ) || true
# solid: two-block plate, uniform cells
sed -e "s/hex (0 1 4 5 6 7 10 11) (62 24 1)/hex (0 1 4 5 6 7 10 11) ($N1 $NY 1)/" \
    -e "s/hex (1 2 3 4 7 8 9 10) (368 24 1)/hex (1 2 3 4 7 8 9 10) ($N2 $NY 1)/" \
    "$GEN/solid_blockMeshDict" > "$S/system/blockMeshDict"
grep -q "($N1 $NY 1)" "$S/system/blockMeshDict" && grep -q "($N2 $NY 1)" "$S/system/blockMeshDict"
( cd "$S" && blockMesh > log.blockMesh 2>&1 && checkMesh -noFunctionObjects > log.checkMesh 2>&1 ) || true
grep -q "Mesh OK" "$F/log.checkMesh" || echo "WARNING: fluid checkMesh not OK ($F/log.checkMesh)"
grep -q "Mesh OK" "$S/log.checkMesh" || echo "WARNING: solid checkMesh not OK ($S/log.checkMesh)"
echo "L$L fluid points md5 $(md5sum "$F/constant/polyMesh/points" 2>/dev/null | cut -d' ' -f1 || md5 -q "$F/constant/polyMesh/points")"
