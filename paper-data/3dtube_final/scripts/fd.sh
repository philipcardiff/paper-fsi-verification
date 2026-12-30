#!/bin/bash
# fd.sh <case root> ... : mesh-motion diffusivity inverseDistance -> inverseFaceDistance (same patch list) in dynamicMeshDict
for c in "$@"; do f=$c/constant/fluid/dynamicMeshDict
  [ "$(grep -c '^diffusivity .*inverseDistance' $f)" = 1 ] || { echo "no single entry in $f"; exit 1; }
  sed -i '/^diffusivity /s/inverseDistance/inverseFaceDistance/' $f; echo "$c: $(grep '^diffusivity' $f)"
done
