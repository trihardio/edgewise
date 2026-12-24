#!/bin/zsh
# pack.sh SERIES -> data/pk/SERIES.tsv : market, hour end, yes bid/ask at the close, bid high/low, ask high/low, trade low/high/mean, volume, open interest
cd "${0:A:h}/data"; mkdir -p pk; cd cd
printf '%s\0' $1-*.json | xargs -0 -n 400 jq -r '(input_filename|rtrimstr(".json")) as $t|.candlesticks[]?|def g(o;k): (o[k+"_dollars"]//o[k]//"");
 [$t,.end_period_ts,g(.yes_bid;"close"),g(.yes_ask;"close"),g(.yes_bid;"high"),g(.yes_bid;"low"),g(.yes_ask;"high"),g(.yes_ask;"low"),g(.price;"low"),g(.price;"high"),g(.price;"mean"),(.volume_fp//.volume//"0"),(.open_interest_fp//.open_interest//"0")]|@tsv' > ../pk/$1.tsv.part && mv ../pk/$1.tsv.part ../pk/$1.tsv; wc -l ../pk/$1.tsv
