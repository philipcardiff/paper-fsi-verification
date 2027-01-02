# LINUX_SERVER: OpenFOAM v2512 (system package) + PETSc 3.24 + solids4foam development 0fcb7307c (MMS revision study, second batch)
source /usr/lib/openfoam/openfoam2512/etc/bashrc
export WM_PROJECT_USER_DIR=${WM_PROJECT_USER_DIR_MMS:?set to the user directory of the build}
export FOAM_USER_APPBIN=$WM_PROJECT_USER_DIR/platforms/$WM_OPTIONS/bin
export FOAM_USER_LIBBIN=$WM_PROJECT_USER_DIR/platforms/$WM_OPTIONS/lib
export PATH=$FOAM_USER_APPBIN:$PATH
export LD_LIBRARY_PATH=$FOAM_USER_LIBBIN:$LD_LIBRARY_PATH
export PETSC_DIR=${PETSC_DIR:-/opt/petsc/current}
export PETSC_ARCH=
export LD_LIBRARY_PATH=$PETSC_DIR/lib:$LD_LIBRARY_PATH
export PATH=$WM_PROJECT_USER_DIR/solids4foam/applications/scripts:$PATH
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
