#!/bin/bash
S=$(cd "$(dirname "$0")" && pwd)/run_member.sh; L=$PWD/logs; mkdir -p "$L"
for v in base30 it100 tight100; do $S $v mesh mesh64 2 > $L/$v-mesh64.out 2>&1; done
$S it100 mesh mesh96 2 > $L/it100-mesh96.out 2>&1
