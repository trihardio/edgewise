#!/bin/zsh
# hourly quotes, one request at a time: dl_cd.sh "SERIES:FROM:TO" ...
cd "${0:A:h}"
for j in "$@"; do IFS=: read -r s a b <<< "$j"; c=$(mktemp); ./urls.sh $s $a $b > $c; curl -K $c; echo "$j asked $(grep -c '^url' $c), have $(ls data/cd | grep -c "^$s-")"; done
