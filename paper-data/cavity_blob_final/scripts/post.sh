#!/bin/bash
# Statistics and checkMesh of every finished run -> stats.csv, checkmesh.txt
source ${ENVFILE:?}
F=${WORK:?}; C=${INPUTS:?}
echo "run,mesh_solves,one_iteration,mean_its,max_its,at_maxIter,largest_final_residual,zero_residual_solves,coupled_steps,mean_coupling,max_coupling,steps_at_limit,floor_accepted,largest_r_accepted_by_tolerance,largest_mismatch_accepted_by_floor_m,solid_reasons,pimple_not_converged,solid_at_max,fatal_or_nan" > $F/stats.csv
: > $F/checkmesh.txt
one() { local lab=$1 d=$2 lim=$3 t=$4; [ -d $d ] || { echo "$lab missing"; return; }
  python3 $F/stats.py $lab $d $lim >> $F/stats.csv
  for x in $t; do local T=$F/chk/$lab; rm -rf $T; mkdir -p $T/0; cp -r $d/system $d/constant $T/; cp -r $d/$x $T/ || continue
    echo "== $lab t=$x" >> $F/checkmesh.txt
    (cd $T; checkMesh -region fluid -time $x -allGeometry -allTopology > log.checkMesh 2>&1; grep -i "non-orthog\|skewness\|aspect\|Mesh OK\|Failed\|\*\*\*\|Min volume\|face weight\|volume ratio" log.checkMesh) >> $F/checkmesh.txt; done; }
for L in 1 2 3; do one cavity_old_L$L $C/cavity/L$L/verification/work/aitken/mesh$L 20 200; done
one cavity_old_L4 ${INPUTS_L4:?}/cavity/final/L4/verification/work/aitken/mesh4 40 200
for L in 1 2 3; do one cavity_new_L$L $F/cases/cavity_L$L/verification/work/aitken/mesh$L 20 200; one cavity_dt0625_L$L $F/cases/cavity_dt0625/verification/work/aitken/mesh$L 20 200; done
one cavity_new_L4 $F/cases/cavity_L4/verification/work/aitken/mesh4 40 200
for L in 1 2 3 4; do one cavity_tight_L$L $F/cases/cavity_tight_L$L/verification/work/aitken/mesh$L 100 200; done
for x in 0.5 1 2 4; do one blob_old_x$x $C/blob/mesh/verification/work/mesh_x$x 100 "1 3"; done
for x in 0.5 1; do one blob_new_x$x $F/cases/blob_L12/verification/work/mesh_x$x 100 "1 3"; one blob_solid_x$x $F/cases/blob_solid/verification/work/mesh_x$x 100 3; done
for x in 2 4; do one blob_new_x$x $F/cases/blob_L34/verification/work/mesh_x$x 100 "1 3"; one blob_tol6_x$x $F/cases/blob_tol6/verification/work/mesh_x$x 100 3; done
for t in 0.25 0.125 0.0625 0.03125 0.015625 0.0078125; do one blob_time_old_$t $C/blob/time/verification/work/time_dt$t 100 ""; one blob_time_new_$t $F/cases/blob_time/verification/work/time_dt$t 100 ""; done
echo POST DONE
: > $F/point_diff.txt
for L in 1 2 3 4; do O=$C/cavity/L$L; [ $L = 4 ] && O=${INPUTS_L4:?}/cavity/final/L4
  python3 $F/point_diff.py cavity_L$L $O/verification/work/aitken/mesh$L $F/cases/cavity_L$L/verification/work/aitken/mesh$L 200 >> $F/point_diff.txt; done
for x in 0.5 1 2 4; do case $x in 0.5|1) n=blob_L12;; *) n=blob_L34;; esac
  python3 $F/point_diff.py blob_x$x $C/blob/mesh/verification/work/mesh_x$x $F/cases/$n/verification/work/mesh_x$x 3 >> $F/point_diff.txt; done
