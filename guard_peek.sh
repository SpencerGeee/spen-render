# Contact sheet of the Rocketbox previews (Microsoft, MIT licence), to choose people from.
mkdir -p out cache/peek; R=https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/HEAD
curl -s "https://api.github.com/repos/microsoft/Microsoft-Rocketbox/git/trees/HEAD?recursive=1" | python -c "import json,sys;[print(t['path']) for t in json.load(sys.stdin)['tree'] if t['path'].startswith('Assets/Avatars') and t['path'].endswith('.png') and 'Child' not in t['path']]" > l.txt
while read p; do n=$(basename "$p"); [ -f cache/peek/$n ] || curl -sfL -o cache/peek/$n "$R/$p"; done < l.txt
montage -label '%t' cache/peek/*.png -resize 260x340 -tile 12x -geometry +2+2 out/people.jpg; identify out/people.jpg
