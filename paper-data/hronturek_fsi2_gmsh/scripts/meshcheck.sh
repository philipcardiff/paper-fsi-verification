#!/bin/bash
# Usage (on Sonic): meshcheck.sh CASE TIME  -> fluid checkMesh at a checkpoint, in a copy
# (does not write into the running case). Prints non-orthogonality, skewness, min volume.
: "${SCRATCH:?directory that holds the builds and the cases}"
source ~/OpenFOAM/env-v2512.sh >/dev/null 2>&1
c=$SCRATCH/fsi2gmsh/cases/$1; t=$2; w=$SCRATCH/fsi2gmsh/meshcheck/$1_t$t
rm -rf $w; mkdir -p $w; cp -r $c/system $c/constant $w/
for p in $c/processor*; do q=$w/$(basename $p); mkdir -p $q/constant $q/$t
  cp -r $p/constant/fluid $q/constant/; cp -r $p/$t/fluid $q/$t/; done
cd $w && reconstructPar -region fluid -time $t -fields '(pointDisplacement)' > log.rec 2>&1 || { tail log.rec; exit 1; }
checkMesh -region fluid -time $t -noFunctionObjects > log.checkMesh 2>&1
grep -E "non-orthogonality Max|Max skewness|Min volume|Mesh OK|Failed" log.checkMesh
rm -rf $w/processor*
