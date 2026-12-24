#!/bin/zsh
# the held-back period: every settled 15-minute BTC market after 2026-11-04, list and one-minute quotes (every 2nd market)
cd "${0:A:h}/data"; mkdir -p b15live; K=https://api.elections.kalshi.com/trade-api/v2; c=""
for n in {0..12}; do f=b15live/list_$n.json; [[ -s $f ]] || { curl -s -m 60 --retry 4 -A paper-research-reader "$K/markets?series_ticker=KXBTC15M&status=settled&limit=1000&cursor=$c" -o $f; sleep .3; }; c=$(jq -r '.cursor//""' $f); [[ -z $c ]] && break; done
cat b15live/list_*.json | jq -r '.markets[]|[.ticker,.close_time,.result,.volume_fp,.floor_strike,.expiration_value]|@tsv' | sort -u > b15live/list.tsv; wc -l b15live/list.tsv
awk 'NR%2==0' b15live/list.tsv | while IFS=$'\t' read -r t e rest; do [[ -s b15live/$t.json ]] && continue; c=$(date -j -u -f %Y-%m-%dT%H:%M:%SZ ${e:0:19}Z +%s); print "next\nurl = \"$K/series/KXBTC15M/markets/$t/candlesticks?start_ts=$((c-900))&end_ts=$c&period_interval=1\"\noutput = \"b15live/$t.json\"\nsilent\ncompressed\nfail\nretry = 4\nmax-time = 60\nuser-agent = \"paper-research-reader\""; done | sed 1d > b15live/k.cfg
curl -K b15live/k.cfg; ls b15live | wc -l
