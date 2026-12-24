#!/bin/zsh
# live period (closed after 2026-11-04): one call an event gives hourly quotes of all its markets -> data/ev/<event>.json
cd "${0:A:h}/data"; mkdir -p ev; K=https://api.elections.kalshi.com/trade-api/v2; c=$(mktemp)
for s in "$@"; do cat mk/${s}_*.json | jq -r --arg s $s --arg K $K --arg P "$PWD" '[.m[]|select(.c>="2026-11-05T12")]|unique_by(.e)[]|select(.c)|(.c[0:19]+"Z"|fromdate) as $c|"next\nurl = \"\($K)/series/\($s)/events/\(.e)/candlesticks?start_ts=\($c-162000)&end_ts=\($c+3600)&period_interval=60\"\noutput = \"\($P)/ev/\(.e).json\"\nsilent\ncompressed\nfail\nretry = 4\nmax-time = 60\nuser-agent = \"paper-research-reader\""'; done | sed 1d > $c
grep -c '^url' $c; curl -K $c; ls ev | wc -l
