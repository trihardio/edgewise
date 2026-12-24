#!/bin/zsh
# the unread half of the held-back 15-minute BTC markets (odd rows), up to the last day of the bars
cd "${0:A:h}/data"; mkdir -p b15odd; K=https://api.elections.kalshi.com/trade-api/v2
awk 'NR%2==1 && $2<"2026-12-11"' b15live/list.tsv | while IFS=$'\t' read -r t e rest; do [[ -s b15odd/$t.json ]] && continue; c=$(date -j -u -f %Y-%m-%dT%H:%M:%SZ ${e:0:19}Z +%s); print "next\nurl = \"$K/series/KXBTC15M/markets/$t/candlesticks?start_ts=$((c-900))&end_ts=$c&period_interval=1\"\noutput = \"b15odd/$t.json\"\nsilent\ncompressed\nfail\nretry = 4\nmax-time = 60\nuser-agent = \"paper-research-reader\""; done | sed 1d > b15odd.cfg
curl -K b15odd.cfg; ls b15odd | wc -l
