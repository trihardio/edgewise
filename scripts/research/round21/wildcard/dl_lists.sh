#!/bin/zsh
# list all settled markets of the given Kalshi series (archive + live), 1000 a page
cd "${0:A:h}/data/mk"; K=https://api.elections.kalshi.com/trade-api/v2
for s in "$@"; do for kind in historical/markets markets; do
  c=""; n=0; k=${kind%%/*}
  while :; do
    f=${s}_${k}_$n.json
    if [[ ! -s $f ]]; then
      x=""; [[ $k = markets ]] && x="&status=settled"
      curl -s -m 60 --retry 5 -A paper-research-reader "$K/$kind?series_ticker=$s&limit=1000$x&cursor=$c" | jq -c '{cursor,m:[.markets[]?|{t:.ticker,e:.event_ticker,o:.open_time,c:.close_time,r:.result,v:.volume_fp,f:.floor_strike,h:.cap_strike,st:.strike_type,x:.expiration_value}]}' > $f.part && mv $f.part $f; sleep .25
    fi
    c=$(jq -r '.cursor // ""' $f); [[ -z $c ]] && break; n=$((n+1))
  done; done
  echo $s $(cat ${s}_*.json | jq -s '[.[].m|length]|add')
done
