set -e
[ -f out/estate_raw.glb ] || exit 0
npm i --silent --no-save --prefix /tmp/gt @gltf-transform/cli@4 && T=/tmp/gt/node_modules/.bin/gltf-transform
$T quantize out/estate_raw.glb /tmp/q.glb --quantize-position 16 --quantize-texcoord 16 --quantize-generic 12
$T meshopt /tmp/q.glb out/estate.glb --level high
$T inspect out/estate.glb | grep -E "homes|p15|ground" | cut -c1-200 | head -12
ls -la out
