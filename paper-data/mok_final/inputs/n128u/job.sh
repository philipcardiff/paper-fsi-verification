#!/bin/bash
#SBATCH -p shared -N 1 -n 8 --time=12:00:00 --no-requeue -J mok891:n128u -o <base>/logs/%x-%j.out
source <base>/env858.sh
cd <base>/runs/n128u; blockMesh -region fluid > log.bm.f; blockMesh -region solid > log.bm.s
decomposePar -region fluid > log.dp.f; decomposePar -region solid > log.dp.s
mpirun -np 8 solids4Foam -parallel > log.solids4Foam 2>&1; echo rc=$?
reconstructPar -region fluid > log.rp.f 2>&1; reconstructPar -region solid > log.rp.s 2>&1
checkMesh -region fluid -time 0: > log.checkMesh 2>&1
