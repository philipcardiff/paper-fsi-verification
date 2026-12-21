#!/bin/bash
#SBATCH --partition=shared
#SBATCH --nodes=1
#SBATCH --constraint=6542
#SBATCH --no-requeue
#SBATCH --output=mms-%j.out
# Env: CASE (case directory written by series.py make)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$CASE" || exit 1
rm -f DONE FAILED
hostname > host.txt; date >> host.txt
SECONDS=0
./Allrun
rc=$?
echo "real $SECONDS" > time.log
date >> host.txt
if [ $rc -eq 0 ] && grep -q "^End" log.solids4Foam; then touch DONE; else touch FAILED; fi
