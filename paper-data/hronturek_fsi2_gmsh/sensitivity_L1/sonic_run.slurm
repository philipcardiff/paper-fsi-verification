#!/bin/bash
#SBATCH --partition=long
#SBATCH --nodes=1
#SBATCH --constraint=infiniband&6542
#SBATCH --no-requeue
# L1 coupling/time-step sensitivity of the partitioned FSI2 on the Gmsh mesh family (verification paper), case CASE (copied
# from $SCRATCH/fsi2gmsh/cases/g1_np24 with one setting changed; see sensitivity.txt). Build: solids4foam verification/fsi3-gmsh-
# partitioned 9e6d1bfb2 in $SCRATCH/OpenFOAM/gmshpart-v2512. Restart-safe.
: "${SCRATCH:?directory that holds the builds and the cases}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
source ~/OpenFOAM/env-v2512.sh
export WM_PROJECT_USER_DIR=$SCRATCH/OpenFOAM/gmshpart-v2512
export FOAM_USER_LIBBIN=$WM_PROJECT_USER_DIR/platforms/$WM_OPTIONS/lib
export FOAM_USER_APPBIN=$WM_PROJECT_USER_DIR/platforms/$WM_OPTIONS/bin
export PATH=$FOAM_USER_APPBIN:$PATH LD_LIBRARY_PATH=$FOAM_USER_LIBBIN:$LD_LIBRARY_PATH
hostname; lscpu | grep "Model name"; date; which solids4Foam
cd $SCRATCH/fsi2gmsh_l1sens/cases/$CASE || exit 1
last=$(\ls -1 processor0 | grep -E '^[0-9.e+-]+$' | sort -g | tail -1)
if [ -n "$last" ] && [ "$last" != "0" ]; then
    echo "restart from t = $last"; foamDictionary -entry startFrom -set latestTime system/controlDict
    log=log.solids4Foam.from$last
else
    foamDictionary -entry startFrom -set startTime system/controlDict; log=log.solids4Foam
fi
{ echo "solids4Foam: $(which solids4Foam)"; git -C $SCRATCH/s4f-gmshpart rev-parse HEAD; date; } >> run_provenance.txt
mpirun -np $SLURM_NTASKS solids4Foam -parallel > $log 2>&1
echo "run exit=$?"; date
