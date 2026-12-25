#!/bin/sh
# Fetch every finished run into out/<scene>/full (big hero stills into poster), three at a time. Safe to run again: fetched runs are listed in out/done.txt.
cd "$(dirname "$0")"; touch out/done.txt; gh api "repos/SpencerGeee/spen-render/releases?per_page=100" --jq '.[].tag_name' > out/have.txt
gh api "repos/SpencerGeee/spen-render/actions/runs?per_page=100" --jq '.workflow_runs[]|select(.conclusion=="success")|[.id,.display_title]|@tsv' | while read id scene shot size spp; do
  grep -qx "$id" out/have.txt || continue; grep -qx "$id" out/done.txt && continue; case $size in 1920x1080|1080x1920) d=$scene/poster;; 1600x900|1000x1250|1280x720|576x1024|1440x810|648x1152) d=$scene/full;; *) continue;; esac; echo "$id $d"; done > out/todo.txt
wc -l < out/todo.txt; xargs -P 3 -L 1 sh -c 'sh get.sh $0 $1 && echo $0 >> out/done.txt' < out/todo.txt
