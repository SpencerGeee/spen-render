#!/bin/sh
# Whole film for a scene: sh full.sh scene 1440x810 648x1152 spp
W=$(python -c "import json;print(json.dumps([','.join(map(str,range(i,48,12))) for i in range(12)]))"); T=$(python -c "import json;f=[round(i*47/23) for i in range(24)];print(json.dumps([','.join(map(str,f[i::6])) for i in range(6)]))")
gh workflow run render.yml -f scene=$1 -f size=$2 -f spp=$4 -f "frames=$W" | tail -1; gh workflow run render.yml -f scene=$1 -f size=$3 -f spp=$4 -f "frames=$T" | tail -1
