#!/bin/bash
#SBATCH -p shared -N 1 -n 6 --time=05:00:00 --no-requeue -J mok891:n96u -o <base>/logs/%x-%j.out
source <base>/env858.sh
cd <base>/runs/n96u; blockMesh -region fluid > log.bm.f; blockMesh -region solid > log.bm.s
if [ 6 -gt 1 ]; then decomposePar -region fluid > log.dp.f; decomposePar -region solid > log.dp.s
 mpirun -np 6 solids4Foam -parallel > log.solids4Foam 2>&1; echo rc=$?
 reconstructPar -region fluid > log.rp.f 2>&1; reconstructPar -region solid > log.rp.s 2>&1; rm -rf processor*
else solids4Foam > log.solids4Foam 2>&1; echo rc=$?; fi
checkMesh -region fluid -time 0: > log.checkMesh 2>&1
