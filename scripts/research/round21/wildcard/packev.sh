#!/bin/zsh
# packev.sh SERIES... -> data/pk/ev_SERIES.tsv from the event files
cd "${0:A:h}/data"; mkdir -p pk; cd ev
for s in "$@"; do printf '%s\0' $s-*.json | xargs -0 -n 300 jq -r '. as $r|range(0;(.market_tickers|length)) as $i|$r.market_tickers[$i] as $t|$r.market_candlesticks[$i][]?|def g(o;k): (o[k+"_dollars"]//o[k]//"");
 [$t,.end_period_ts,g(.yes_bid;"close"),g(.yes_ask;"close"),g(.yes_bid;"high"),g(.yes_bid;"low"),g(.yes_ask;"high"),g(.yes_ask;"low"),g(.price;"low"),g(.price;"high"),g(.price;"mean"),(.volume_fp//"0"),(.open_interest_fp//"0")]|@tsv' > ../pk/ev_$s.tsv; done; wc -l ../pk/ev_* | tail -1
