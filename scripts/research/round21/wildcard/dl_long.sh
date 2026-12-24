#!/bin/zsh
# dl_long.sh SERIES FROM : 4-hourly is not offered, so hourly quotes from 45 h to 8 days before the close -> data/cdl, packed to data/pk/L_<series>.tsv
cd "${0:A:h}/data"; mkdir -p cdl; c=$(mktemp)
cat mk/$1_*.json | jq -r --arg a $2 --arg s $1 '.m[]|select(.c[0:10]>=$a and (.v|tonumber)>0)|(.c[0:19]+"Z"|fromdate) as $c|([(.o[0:19]+"Z"|fromdate),$c-691200]|max) as $o|select($o<$c-162000)|
 (if .c<"2026-11-04T12" then "historical/markets/"+.t else "series/"+$s+"/markets/"+.t end) as $p|[.t,"https://api.elections.kalshi.com/trade-api/v2/"+$p+"/candlesticks?start_ts=\($o)&end_ts=\($c-158400)&period_interval=60"]|@tsv' | sort -u |
while IFS=$'\t' read -r t u; do [[ -s cdl/$t.json ]] || print -r -- "next
url = \"$u\"
output = \"$PWD/cdl/$t.json\"
silent
compressed
fail
retry = 4
max-time = 60
user-agent = \"paper-research-reader\""; done | sed 1d > $c
echo $1 asks $(grep -c '^url' $c); curl -K $c; cd cdl
printf '%s\0' $1-*.json | xargs -0 -n 400 jq -r '(input_filename|rtrimstr(".json")) as $t|.candlesticks[]?|def g(o;k): (o[k+"_dollars"]//o[k]//"");
 [$t,.end_period_ts,g(.yes_bid;"close"),g(.yes_ask;"close"),g(.yes_bid;"high"),g(.yes_bid;"low"),g(.yes_ask;"high"),g(.yes_ask;"low"),g(.price;"low"),g(.price;"high"),g(.price;"mean"),(.volume_fp//.volume//"0"),(.open_interest_fp//.open_interest//"0")]|@tsv' > ../pk/L_$1.tsv.part && mv ../pk/L_$1.tsv.part ../pk/L_$1.tsv; wc -l ../pk/L_$1.tsv
