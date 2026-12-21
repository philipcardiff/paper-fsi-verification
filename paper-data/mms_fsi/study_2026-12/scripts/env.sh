# Sonic environment of the study (isolated solids4foam development 0fcb7307c build, OpenFOAM v2512, PETSc 3.24.1)
# Set before sourcing: OPENFOAM_ENV, the script that loads OpenFOAM; SOLIDS4FOAM_ROOT, the source tree; and
# WM_PROJECT_USER_DIR_MMS, the user directory of the build
source "${OPENFOAM_ENV:-$HOME/OpenFOAM/env-v2512.sh}"
export SOLIDS4FOAM_ROOT=${SOLIDS4FOAM_ROOT:?}
export WM_PROJECT_USER_DIR=${WM_PROJECT_USER_DIR_MMS:?}
export FOAM_USER_LIBBIN=$WM_PROJECT_USER_DIR/platforms/$WM_OPTIONS/lib
export FOAM_USER_APPBIN=$WM_PROJECT_USER_DIR/platforms/$WM_OPTIONS/bin
export PATH=$FOAM_USER_APPBIN:$SOLIDS4FOAM_ROOT/applications/scripts:$PATH
export LD_LIBRARY_PATH=$FOAM_USER_LIBBIN:$LD_LIBRARY_PATH
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
