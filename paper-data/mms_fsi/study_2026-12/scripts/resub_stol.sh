#!/bin/bash
# Rerun a case that stopped at the solid Newton round-off floor, with snes_stol 1e-12
HERE=$(cd "$(dirname "$0")" && pwd)
cd "${MMS_ROOT:-.}" || exit 1   # directory that holds runs/
d=runs/$1; np=${2:-1}; t=${3:-4:00:00}
grep -q DIVERGED_MAX_IT $d/log.solids4Foam || { echo "$d: not a Newton failure"; exit 1; }
sed -i "s/snes_stol \"0\";/snes_stol \"1e-12\";/" $d/system/solid/fvSolution
echo "manual edit: solid snes_stol 1e-12 (Newton round-off floor)" >> $d/ARGS
find $d -maxdepth 1 -mindepth 1 \( -name "[1-9]*" -o -name "0.*" -o -name "processor*" -o -name postProcessing -o -name FAILED \) -exec rm -rf {} +
sbatch -J "mms:${1//\//:}" -n $np -t $t --export=ALL,CASE=$PWD/$d "$HERE/run_one.slurm"
