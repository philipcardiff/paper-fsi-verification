#!/bin/bash
# setup.sh: coupling-test study on the manufactured FSI solution, n = 64.
# Each case is a copy of the inputs of a published standard run (series V of mms_standard; V-I of iqn_mms).
# Only outerCorrTolerance (with the Robin tolerances scaled as in fsi.sh), requireAllResidualMeasures and,
# where stated, outerCorrAbsoluteTolerance are changed.
R=RUNS_ROOT/mmscpl; M=RUNS_ROOT/mmsstd/runs; I=RUNS_ROOT/iqnmms/runs/V-I
mkdir -p $R/runs $R/logs; cd $R
mk() { # <A|I|R> <dt> <tol> <all|min> [nofloor]
  local c=$1 dt=$2 t=$3 k=$4 fl=$5 src=$M/V-$1/n64_dt$2 d=$R/runs/$1-$4-$3$5/n64_dt$2
  [ -e $d/DONE ] && return
  [ -e $d ] && { echo "exists, not finished: $d"; return; }
  [ $c = I ] && src=$M/V-A/n64_dt$dt
  mkdir -p $d; cp -r $src/{0,constant,system,Allrun} $d/; rm -rf $d/constant/*/polyMesh $d/constant/*.withDefaultValues $d/constant/*/*.withDefaultValues
  if [ $c = I ]; then
    cp $I/n64_dt0.005/constant/fsiProperties $d/constant/; cp $I/n64_dt0.005/Allrun $d/
    [ $dt = 0.000625 ] && sed -i 's/requireAllResidualMeasures yes;/requireAllResidualMeasures yes; outerCorrAbsoluteTolerance 1e-10;/' $d/constant/fsiProperties
  fi
  local f=$d/constant/fsiProperties y=yes; [ $k = min ] && y=no
  sed -i "s/outerCorrTolerance [^;]*;/outerCorrTolerance $t;/; s/requireAllResidualMeasures yes/requireAllResidualMeasures $y/" $f
  sed -i "s/robinPressureTolerance [^;]*;/robinPressureTolerance $t;/; s/robinFluxTolerance [^;]*;/robinFluxTolerance $(python3 -c "print('%g'%(10*$t))");/" $f
  [ -n "$fl" ] && sed -i 's/outerCorrAbsoluteTolerance[^;]*;//' $f
  echo "n=64 dt=$dt $c test=$k tol=$t $fl src=$src" > $d/ARGS
  echo $d >> $R/list.$dt
}
rm -f list.0.005 list.0.000625
for dt in 0.005 0.000625; do for t in 1e-6 1e-5 1e-4 1e-3; do for k in all min; do for c in A I R; do mk $c $dt $t $k; done; done; done; done
for c in A I R; do mk $c 0.005 1e-8 all; done
for c in I R; do mk $c 0.000625 1e-8 all nofloor; done
wc -l list.*
