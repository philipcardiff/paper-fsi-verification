#!/bin/bash
# Spatial errors with the temporal error extrapolated out, for the three spatial studies
HERE=$(cd "$(dirname "$0")" && pwd)
cd "${MMS_ROOT:-.}" || exit 1   # directory that holds runs/ and collected/
out=collected/sextrap.csv; rm -f $out
for s in "s-A evalExact" "s-R evalExact" "s-A-sin4 evalExactSin4" "s-R-sin4 evalExactSin4"; do set -- $s
  args=""; for n in 16 32 64 128; do
    a=runs/$1/n${n}_dt0.00125; b=runs/$1/n${n}_dt0.000625
    [ -f $a/DONE ] && [ -f $b/DONE ] && args="$args $a $b"
  done
  python3 "$HERE/sextrap.py" $out $1 $2 $args
done
