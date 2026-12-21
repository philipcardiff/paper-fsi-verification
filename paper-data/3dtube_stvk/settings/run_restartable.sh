#!/bin/bash
# Restart-safe run of a driver-generated 3dTube case (Robin-Neumann).
#   CASE_DIR: case prepared by the verification driver (prepare_case)
# First segment: Allrun preparation (robin links, blockMesh, decomposePar).
# Later segments: startFrom latestTime picks up the newest processor*/ time;
# the previous solver log and the (overwritten-on-start) fsiResiduals.dat are
# kept with a segment suffix. SIGUSR1 (sent by Slurm before the time limit)
# sets stopAt writeNow so that the last state is written for a restart.
# Resubmit the same script to continue.

# S4F_ENV: script that loads OpenFOAM and the solids4foam build; SOLIDS4FOAM_ROOT: its source tree
source "${S4F_ENV:?}"
set -u
cd "$CASE_DIR" || exit 1
NP=${SLURM_NTASKS:?}
{ echo "=== segment start $(date) job ${SLURM_JOB_ID:-} on $(hostname) ntasks $NP";
  lscpu | grep -E "Model name|^CPU\(s\)";
  echo "solids4foam $(git -C "$SOLIDS4FOAM_ROOT" log -1 --oneline)";
  which solids4Foam; echo "load: $(uptime)"; } >> log.environment 2>&1

if [ ! -d processor0 ]; then
    # Preparation part of the driver-modified Allrun (everything before the solver call)
    sed '/runParallel solids4Foam/,$d' Allrun > Allprepare
    chmod +x Allprepare
    ./Allprepare > log.Allprepare 2>&1 || { echo "Allprepare failed"; exit 1; }
    grep -q "^End" log.decomposePar.solid || { echo "decomposePar failed"; exit 1; }
fi

latest=$(ls -1 processor0 | grep -E '^[0-9.eE+-]+$' | sort -g | tail -1)
nseg=$(ls -1 log.solids4Foam.seg* 2>/dev/null | wc -l)
if [ -f log.solids4Foam ]; then
    mv log.solids4Foam log.solids4Foam.seg$((nseg + 1))
    [ -f postProcessing/fsiResiduals.dat ] && \
        mv postProcessing/fsiResiduals.dat postProcessing/fsiResiduals.dat.seg$((nseg + 1))
fi
echo "starting from time $latest" >> log.environment
sed -i 's/^stopAt .*;/stopAt          endTime;/' system/controlDict

trap 'echo "SIGUSR1 at $(date): stopAt writeNow" >> log.environment;
      sed -i "s/^stopAt .*;/stopAt          writeNow;/" system/controlDict' USR1

mpirun -n $NP solids4Foam -parallel < /dev/null > log.solids4Foam 2>&1 &
pid=$!
rc=0
while kill -0 $pid 2>/dev/null; do wait $pid; rc=$?; done
echo "=== segment end $(date) rc $rc" >> log.environment
sed -i 's/^stopAt .*;/stopAt          endTime;/' system/controlDict
exit $rc
