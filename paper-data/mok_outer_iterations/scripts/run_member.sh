#!/bin/bash
# usage: run_member.sh VARIANT STUDY MEMBER CORES
# SOLIDS4FOAM_ROOT: solids4foam source tree; the runs go to $MEMBERS (default: members/ in the current directory)
SC=$(cd "$(dirname "$0")" && pwd)
MEMBERS=${MEMBERS:-$PWD/members}
VARIANT=$1 STUDY=$2 MEMBER=$3 CORES=$4
source "$SC/env.sh"
S4F=$SOLIDS4FOAM_ROOT
S4FLIB=$FOAM_USER_LIBBIN
D=$MEMBERS/${VARIANT}_${STUDY}_${MEMBER}
rm -rf $D; mkdir -p $D
ln -s $S4F/etc $D/etc; mkdir -p $D/src; ln -s $S4F/src/solids4FoamModels $D/src/solids4FoamModels
cp -a $S4F/tutorials/fluidSolidInteraction/mokLidDrivenCavity $D/
python3 $SC/patch_fvsolution.py $D/mokLidDrivenCavity/system/fluid/fvSolution.relaxed $VARIANT || exit 1
diff $S4F/tutorials/fluidSolidInteraction/mokLidDrivenCavity/system/fluid/fvSolution.relaxed $D/mokLidDrivenCavity/system/fluid/fvSolution.relaxed
export FOAM_USER_LIBBIN=$D/priv/lib FOAM_MODULE_LIBBIN=$D/priv/lib; mkdir -p $FOAM_USER_LIBBIN
export DYLD_LIBRARY_PATH=$FOAM_USER_LIBBIN:$S4FLIB:$DYLD_LIBRARY_PATH
export FOAM_LD_LIBRARY_PATH=$FOAM_USER_LIBBIN:$S4FLIB:$FOAM_LD_LIBRARY_PATH
hostname; date; which solids4Foam; git -C $S4F rev-parse HEAD
python3 $SC/run_one.py $D/mokLidDrivenCavity $STUDY $MEMBER $CORES; echo "rc=$?"; date
L=$(find $D -name log.solids4Foam | head -1)
python3 $SC/parse_log.py $L $D/outer_iterations.csv && echo parsed
