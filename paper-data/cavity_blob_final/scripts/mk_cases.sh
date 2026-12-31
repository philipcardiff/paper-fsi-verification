#!/bin/bash
# Environment: INPUTS cases with the inverseDistance setting, S4F_SRC solids4foam source tree, WORK work directory
# Create the cases: inputs of the 62860e03f runs (cheap860), which gave results byte-identical to
# the published 482fa4623 ones. old/: unchanged. new/: only the diffusivity line differs.
# Check arms start from new/ and change only the tolerances named below.
set -e
O=${INPUTS:?}; S=${S4F_SRC:?}; R=${WORK:?}/cases
mkdir -p $R ${WORK:?}/logs
for l in etc src ThirdParty; do ln -sfn $S/$l $R/$l; done
cparm() { [ -e $2 ] && { echo "$2 exists"; return; }; mkdir -p $2
  rsync -a --exclude work --exclude 'work_*' --exclude postProcessing --exclude 'processor*' --exclude 'log.*' \
    --exclude run_provenance.txt --exclude __pycache__ --exclude dynamicCode --exclude '*.pyc' $1/ $2/; echo "created $2"; }
face() { sed -i 's/quadratic inverseDistance (interface)/quadratic inverseFaceDistance (interface)/' $1/constant/fluid/dynamicMeshDict
  grep -q 'quadratic inverseFaceDistance (interface);' $1/constant/fluid/dynamicMeshDict; }
cparm $O/cavity/L2 $R/old_cavity_L2; cparm $O/blob/mesh $R/old_blob
for L in 1 2 3 4; do cparm $O/cavity/L$L $R/cavity_L$L; face $R/cavity_L$L; done
cparm $R/cavity_L1 $R/cavity_dt0625                     # L1-L3 settings, all at 0.0625 s
cparm $O/blob/mesh $R/blob_L12; face $R/blob_L12; cparm $R/blob_L12 $R/blob_L34
cparm $O/blob/time $R/blob_time; face $R/blob_time
# tight cavity: coupling 1e-7, floor 1e-12 m, limit 100; fluid linear 1e-10; solid rTol 1e-9, sTol 1e-12, linear 1e-13
for L in 1 2 3 4; do d=$R/cavity_tight_L$L; [ -e $d ] && continue; cparm $R/cavity_L$L $d
  sed -i -E 's/(outerCorrTolerance +)1e-5;/\11e-7;/; s/(nOuterCorr +)[0-9]+;/\1100;/; s/(outerCorrAbsoluteTolerance +)1e-10;/\11e-12;/' $d/constant/fsiProperties
  sed -i -E 's/(tolerance +)1e-0[68];/\11e-10;/' $d/system/fluid/fvSolution
  sed -i -E 's/(tolerance +)1e-09;/\11e-13;/' $d/system/solid/fvSolution
  sed -i -E 's/^( *)predictor yes;/&\n\1rTol 1e-9;\n\1sTol 1e-12;/' $d/constant/solid/solidProperties; done
d=$R/blob_tol6; [ -e $d ] || { cparm $R/blob_L34 $d; sed -i -E 's/(outerCorrTolerance +)1e-8;/\11e-6;/' $d/constant/fsiProperties; }
# blob, solid tolerances tightened (the published runs use the defaults rTol 1e-6, sTol 1e-10)
d=$R/blob_solid; [ -e $d ] || { cparm $R/blob_L12 $d; sed -i -E 's/^( *)nCorrectors +1000;/\1nCorrectors 10000;\n\1rTol 1e-9;\n\1sTol 1e-12;/' $d/constant/solid/solidProperties
  sed -i -E 's/(tolerance +)1e-12;/\11e-14;/' $d/system/solid/fvSolution; }
cd $R
{ for p in "$O/cavity/L2 old_cavity_L2" "$O/blob/mesh old_blob" "$O/cavity/L1 cavity_L1" "$O/cavity/L2 cavity_L2" "$O/cavity/L3 cavity_L3" "$O/cavity/L4 cavity_L4" "$O/blob/mesh blob_L12" "$O/blob/time blob_time" \
  "cavity_L3 cavity_tight_L3" "cavity_L4 cavity_tight_L4" "blob_L34 blob_tol6" "blob_L12 blob_solid"; do set -- $p; echo "## $p"; diff -r $1 $2 -x work -x postProcessing -x 'log.*' -x run_provenance.txt -x __pycache__ -x dynamicCode || true; done; } > ../case_diffs.txt
echo MK DONE
# further checks of the time study on L2 (t = 1 s): looser coupling (1e-6, floor 1e-8 m), 100 fluid outer correctors; and L2 to t = 3 s with half the step
for t in 0.015625 0.0078125; do
  d=$R/blob_loose_$t; [ -e $d ] || { cparm $R/blob_time $d; sed -i -E "s/(outerCorrTolerance +)1e-8;/\11e-6;/; s/(outerCorrAbsoluteTolerance +)1e-09;/\11e-8;/" $d/constant/fsiProperties; }
  d=$R/blob_pimple100_$t; [ -e $d ] || { cparm $R/blob_time $d; sed -i -E "s/(nOuterCorrectors +)20;/\1100;/" $d/system/fluid/fvSolution; }
done
cparm $R/blob_L12 $R/blob_L2_dt0.005
# diagnostic only: coefficient of the time-derivative flux correction fixed at 1 in the fluid
d=$R/blob_time_coef1; [ -e $d ] || { cparm $R/blob_time $d; sed -i -E "s/(default +)backward;/\1backward 1;/" $d/system/fluid/fvSchemes; }
# old diffusivity at a coupling tolerance of 1e-6, L4: attribution of the earlier 0.35% change
d=$R/blob_old_tol6; [ -e $d ] || { cparm $R/old_blob $d; sed -i -E "s/(outerCorrTolerance +)1e-8;/\11e-6;/" $d/constant/fsiProperties; }
