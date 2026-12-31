#!/bin/bash
#SBATCH --partition=shared
#SBATCH --nodes=1
#SBATCH --no-requeue
# DIR=<case>, and for KIND=cav: LV, DT[, ENDT]; KIND=blob: STUDY, LV; KIND=blob1: F (factor), DT, ENDT
source ${ENVFILE:?}   # OpenFOAM v2512 and the solids4foam 62860e03f build
hostname; lscpu | grep "Model name"; date
cd ${WORK:?}/cases/$DIR || exit 1
N=$SLURM_NTASKS
echo "job $SLURM_JOB_ID $(hostname) $(git -C $S4F_SRC rev-parse HEAD) kind=$KIND levels=${LV:-} dt=${DT:-} F=${F:-} study=${STUDY:-} ranks=$N" >> run_provenance.txt
ldd $(which solids4Foam) | grep solids4 
LV=${LV//_/,}
case $KIND in
  cav)  cd verification; ./Allverify --variants aitken --levels $LV --delta-t $DT ${ENDT:+--end-time $ENDT} --keep-going > log.Allverify 2>&1 ;;
  blob) cd verification; ./Allverify --study $STUDY ${LV:+--levels $LV} --cores $N --keep-going > log.Allverify 2>&1 ;;
  blob1) python3 -c "
import glob, importlib.util, sys
p = glob.glob('verification/scripts/*.py')[0]
s = importlib.util.spec_from_file_location('v', p); v = importlib.util.module_from_spec(s); s.loader.exec_module(v)
v.WORK_DIR.mkdir(exist_ok=True)
v.run_case('mesh_x$F', float('$F'), float('$DT'), float('$ENDT'), $N, False)" ;;
esac
echo "rc=$?"; date
