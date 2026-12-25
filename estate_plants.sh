set -e
npx -y @gltf-transform/cli@4 optimize out/plants_raw.glb out/plants.glb --compress meshopt --texture-compress webp --texture-size 1024 --simplify false --join false --flatten false --instance false --palette false --prune false --weld false
