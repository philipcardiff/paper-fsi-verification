#!/bin/bash
#SBATCH --partition=long
#SBATCH --nodes=1
#SBATCH --constraint=infiniband&6542
#SBATCH --no-requeue
# Robin-Neumann variant of the L1 partitioned FSI3 on the Gmsh mesh family (verification paper).
# Case CASE in $SCRATCH/fsi3gmsh_l1robin/cases, copied from fsi3gmsh/cases/g1_np24 (IQN-ILS).
# Build: solids4foam verification/fsi3-gmsh-partitioned 9e6d1bfb2 in $SCRATCH/OpenFOAM/gmshpart-v2512.
# Stage A (no time directory > 0): the baseline's rigid, uncoupled Dirichlet-Neumann phase to t = 2.
# Then the plate conditions at t = 2 are switched to elasticWallPressure/elasticWallVelocity and the
# coupling to constant/fsiProperties.robin. Stage B: coupled Robin-Neumann to ENDTIME. Restart-safe.
: "${SCRATCH:?directory that holds the builds and the cases}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
source ~/OpenFOAM/env-v2512.sh
export WM_PROJECT_USER_DIR=$SCRATCH/OpenFOAM/gmshpart-v2512
export FOAM_USER_LIBBIN=$WM_PROJECT_USER_DIR/platforms/$WM_OPTIONS/lib
export FOAM_USER_APPBIN=$WM_PROJECT_USER_DIR/platforms/$WM_OPTIONS/bin
export PATH=$FOAM_USER_APPBIN:$PATH LD_LIBRARY_PATH=$FOAM_USER_LIBBIN:$LD_LIBRARY_PATH
hostname; lscpu | grep "Model name"; date; which solids4Foam
R=$SCRATCH/fsi3gmsh_l1robin
cd $R/cases/$CASE || exit 1
: ${ENDTIME:?set ENDTIME}
prov() { { echo "$1: solids4Foam $(which solids4Foam)"; git -C $SCRATCH/s4f-gmshpart rev-parse HEAD; date; } >> run_provenance.txt; }
latest() { \ls -1 processor0 | grep -E '^[0-9.e+-]+$' | sort -g | tail -1; }

if [ ! -f robin_switched.txt ]; then
    last=$(latest)
    if [ "$last" != "2" ]; then
        # Stage A: baseline set-up (IQN-ILS fsiProperties, DN plate conditions), uncoupled to t = 2
        [ -f constant/fsiProperties.iqnils ] || cp constant/fsiProperties constant/fsiProperties.iqnils
        cp constant/fsiProperties.iqnils constant/fsiProperties
        foamDictionary -entry endTime -set 2 system/controlDict
        if [ -n "$last" ] && [ "$last" != "0" ]; then
            foamDictionary -entry startFrom -set latestTime system/controlDict; log=log.solids4Foam.rigid.from$last
        else
            foamDictionary -entry startFrom -set startTime system/controlDict; log=log.solids4Foam.rigid
        fi
        prov "stage A (rigid DN to t=2)"
        mpirun -np $SLURM_NTASKS solids4Foam -parallel > $log 2>&1
        echo "stage A exit=$?"; date
        [ "$(latest)" = "2" ] || { echo "stage A did not write t = 2"; exit 1; }
    fi
    # Keep a pristine copy of the DN t = 2 state for re-starts of the coupled phase
    for p in processor*; do [ -d start_t2_DN/$p ] || { mkdir -p start_t2_DN/$p && cp -a $p/2 start_t2_DN/$p/; }; done
    python3 $R/to_robin.py . 2 || exit 1
    cp constant/fsiProperties.robin constant/fsiProperties
    echo "switched to Robin-Neumann at t = 2: $(date)" > robin_switched.txt
fi

foamDictionary -entry endTime -set $ENDTIME system/controlDict
foamDictionary -entry startFrom -set latestTime system/controlDict
last=$(latest); log=log.solids4Foam.robin.from$last
# a restart rewrites fsiResiduals.dat: keep the earlier file (read by ht_coupled_analysis.py)
[ -f postProcessing/fsiResiduals.dat ] && mv postProcessing/fsiResiduals.dat postProcessing/fsiResiduals.dat.upto_$last
prov "stage B (Robin-Neumann from t=$last to $ENDTIME)"
mpirun -np $SLURM_NTASKS solids4Foam -parallel > $log 2>&1
echo "stage B exit=$?"; date
