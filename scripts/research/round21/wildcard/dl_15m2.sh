#!/bin/zsh
# sample of settled 15-minute BTC markets with one-minute quotes: every 37th market of the archive
cd "${0:A:h}/data"; mkdir -p b15; K=https://api.elections.kalshi.com/trade-api/v2; c=""
for n in {0..60}; do f=b15/list_$n.json; [[ -s $f ]] || { curl -s -m 60 --retry 4 -A paper-research-reader "$K/historical/markets?series_ticker=KXBTC15M&limit=1000&cursor=$c" -o $f; sleep .3; }; c=$(jq -r '.cursor//""' $f); [[ -z $c ]] && break; done
cat b15/list_*.json | jq -r '.markets[]|[.ticker,.close_time,.result,.volume_fp,.floor_strike,.expiration_value]|@tsv' | sort -u > b15/list.tsv; wc -l b15/list.tsv
awk 'NR%5==2' b15/list.tsv | while IFS=$'\t' read -r t e rest; do [[ -s b15/$t.json ]] && continue; c=$(date -j -u -f %Y-%m-%dT%H:%M:%SZ $e +%s); print "next\nurl = \"$K/historical/markets/$t/candlesticks?start_ts=$((c-900))&end_ts=$c&period_interval=1\"\noutput = \"b15/$t.json\"\nsilent\ncompressed\nfail\nretry = 4\nmax-time = 60\nuser-agent = \"paper-research-reader\""; done | sed 1d > b15/k2.cfg
curl -K b15/k2.cfg; ls b15 | wc -l
