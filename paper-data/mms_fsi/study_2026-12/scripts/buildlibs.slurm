#!/bin/bash
#SBATCH --partition=shared
#SBATCH --ntasks=4
#SBATCH --time=01:00:00
#SBATCH --output=buildlibs-%j.out
# Submit from this directory, with the variables of env.sh set
source ./env.sh
cd "${MMS_CASE:-../../case}" || exit 1
src/Allwmake
for v in "generated evalExact" "generated_flat evalExactFlat" "generated_sin4 evalExactSin4"; do set -- $v
  [ -f ../derive/$1/mmsFsiExact.H ] && g++ -O1 -std=c++17 -I ../derive/$1 src/evalExact.C -o $2 && echo "built $2"; done
ls -l $FOAM_USER_LIBBIN/libmmsFsi*
