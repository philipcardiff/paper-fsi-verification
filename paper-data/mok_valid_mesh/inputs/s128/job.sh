#!/bin/bash
#SBATCH -p shared -N 1 -n 8 --time=20:00:00 --no-requeue -J mokv:s128 -o $SCRATCH/mokvalid/logs/%x-%j.out
source $SCRATCH/mokvalid/env.sh
cd $SCRATCH/mokvalid/runs/s128 || exit 1
echo "job $SLURM_JOB_ID $(hostname) $(git -C $S4F_SRC rev-parse HEAD) np=8"; grep -m1 'model name' /proc/cpuinfo
ldd $(which solids4Foam) | grep -iE 'solids4foam|not found'
blockMesh -region fluid > log.bm.f; blockMesh -region solid > log.bm.s
decomposePar -region fluid > log.dp.f; decomposePar -region solid > log.dp.s
SECONDS=0; mpirun -np 8 solids4Foam -parallel > log.solids4Foam 2>&1; echo "rc=$? wall=$SECONDS s np=8 coreh=$(echo "$SECONDS*8/3600" | bc -l)"
python3 $SCRATCH/mokvalid/scr/sum.py s128
