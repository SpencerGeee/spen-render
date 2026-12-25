#!/bin/sh
# Every page picture of a scene, wide and tall: sh stills.sh scene spp shot...
S=$1; P=$2; shift 2
for n in "$@"; do for z in 1600x900 1000x1250; do gh workflow run render.yml -f scene=$S -f shot=$n -f size=$z -f spp=$P | tail -1; done; done
