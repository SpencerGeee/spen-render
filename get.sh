#!/bin/sh
# Fetch a run's frames, then drop the release: sh get.sh RUN_ID FOLDER
mkdir -p out/$2 out/dl/$1 && gh release download $1 -D out/dl/$1 --clobber && for t in out/dl/$1/*.tar; do tar xf $t -C out/$2; done && rm -rf out/dl/$1 && ls out/$2 | wc -l
