#!/bin/sh
# Errors and timings of a render run: sh log.sh RUN_ID
for J in $(gh run view $1 --json jobs --jq '.jobs[]|select(.status=="completed")|.databaseId'); do gh api --allow-escape-sequences repos/SpencerGeee/spen-render/actions/jobs/$J/logs | sed 's/\x1b\[[0-9;]*m//g' | grep -E "Error|rror:|FRAME|line [0-9]+|Killed|exit code" | grep -v "FRAMES\|CUEW\|##\|SCENE" | tail -9 | cut -c30-260; echo ==; done
