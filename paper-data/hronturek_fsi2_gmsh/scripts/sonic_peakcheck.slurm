#!/bin/bash
#SBATCH --partition=long
#SBATCH --nodes=1
#SBATCH --constraint=infiniband&6542
#SBATCH --no-requeue
#SBATCH --ntasks=24
#SBATCH --time=02:00:00
# Fluid-mesh quality at full flag deflection: a copy of L1 restarted from the t = 8 checkpoint,
# run 0.3 s (> half a period) writing every 25 steps (0.01 s), then checkMesh on every time.
# Does not touch the production case.
: "${SCRATCH:?directory that holds the builds and the cases}"
export OMP_NUM_THREADS=1
source ~/OpenFOAM/env-v2512.sh
export WM_PROJECT_USER_DIR=$SCRATCH/OpenFOAM/gmshpart-v2512
export FOAM_USER_LIBBIN=$WM_PROJECT_USER_DIR/platforms/$WM_OPTIONS/lib
export FOAM_USER_APPBIN=$WM_PROJECT_USER_DIR/platforms/$WM_OPTIONS/bin
export PATH=$FOAM_USER_APPBIN:$PATH LD_LIBRARY_PATH=$FOAM_USER_LIBBIN:$LD_LIBRARY_PATH
s=$SCRATCH/fsi2gmsh/cases/g1_np24; w=$SCRATCH/fsi2gmsh/meshcheck/g1_peak; T=8
rm -rf $w; mkdir -p $w; cp -r $s/system $s/constant $s/0 $w/
for p in $s/processor*; do q=$w/$(basename $p); mkdir -p $q; cp -r $p/constant $p/$T $q/; done
cd $w
foamDictionary -entry startFrom -set latestTime system/controlDict
foamDictionary -entry endTime -set 8.3 system/controlDict
foamDictionary -entry writeInterval -set 25 system/controlDict
foamDictionary -entry purgeWrite -set 0 system/controlDict
mpirun -np 24 solids4Foam -parallel > log.solids4Foam 2>&1; echo "run exit=$?"
mpirun -np 24 checkMesh -parallel -region fluid -allTimes -noFunctionObjects > log.checkMesh 2>&1
grep -E "^Time = |non-orthogonality Max|Max skewness|Min volume|Mesh OK|Failed|\*\*\*" log.checkMesh > summary.txt
