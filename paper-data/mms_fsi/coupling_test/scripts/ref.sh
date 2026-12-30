#!/bin/bash
# ref.sh: tight reference at dt = 6.25e-4: all-measure test at 1e-8 with the absolute floor lowered from 1e-10 to 1e-11 m
# (without a floor, 1e-8 is not reached in the first, nearly motionless step)
cd RUNS_ROOT/mmscpl; rm -f list.ref
for c in A I; do d=$PWD/runs/$c-all-1e-8floor1e-11/n64_dt0.000625; [ -e $d ] && continue
  mkdir -p $d; cp -r runs/$c-all-1e-6/n64_dt0.000625/{0,constant,system,Allrun} $d/; rm -rf $d/constant/*/polyMesh $d/constant/*.withDefaultValues $d/constant/*/*.withDefaultValues
  sed -i 's/outerCorrTolerance [^;]*;/outerCorrTolerance 1e-8;/; s/robinPressureTolerance [^;]*;/robinPressureTolerance 1e-8;/; s/robinFluxTolerance [^;]*;/robinFluxTolerance 1e-07;/; s/outerCorrAbsoluteTolerance[^;]*;//; s/\(requireAllResidualMeasures yes;\)/\1 outerCorrAbsoluteTolerance 1e-11;/' $d/constant/fsiProperties
  echo "n=64 dt=0.000625 $c test=all tol=1e-8 floor=1e-11" > $d/ARGS; echo $d >> list.ref; done
sbatch --parsable --array=1-$(wc -l < list.ref) -t 02:00:00 -J E:ref --export=ALL,LIST=$PWD/list.ref arr.slurm
