#!/bin/zsh
# urls.sh SERIES FROM TO -> curl config that fetches hourly quotes of every market closing in [FROM, TO)
cd "${0:A:h}/data"
cat mk/$1_*.json | jq -r --arg a $2 --arg b $3 --arg s $1 --arg minv ${MINV:-0} '.m[]|select(.c[0:10]>=$a and .c[0:10]<$b and (.v|tonumber)>=($minv|tonumber))|(.c[0:19]+"Z"|fromdate) as $c|([(.o[0:19]+"Z"|fromdate),$c-162000]|max) as $o|
 (if .c<"2026-11-04T12" then "historical/markets/"+.t else "series/"+$s+"/markets/"+.t end) as $p|[.t,"https://api.elections.kalshi.com/trade-api/v2/"+$p+"/candlesticks?start_ts=\($o)&end_ts=\($c+3600)&period_interval=60"]|@tsv' | sort -u |
while IFS=$'\t' read -r t u; do [[ -s cd/$t.json ]] || print -r -- "next
url = \"$u\"
output = \"$PWD/cd/$t.json\"
silent
compressed
fail
retry = 4
max-time = 60
user-agent = \"paper-research-reader\""; done | sed 1d
