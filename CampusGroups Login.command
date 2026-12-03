#!/bin/bash
# Double-click this to sign in to CampusGroups and sync your login to Claude on the web.
# No Terminal typing needed — it opens a browser for you to sign in with UNI + Duo.
cd "$(dirname "$0")" 2>/dev/null
DIR="$HOME/Projects/gsb-api"
if [ ! -d "$DIR" ]; then
  echo "CampusGroups isn't installed yet. See https://github.com/darwie-fang/campusgroups-api#readme"
  echo; read -r -p "Press Return to close."; exit 1
fi
bash "$DIR/setup.sh"
echo; read -r -p "All done — press Return to close this window."
