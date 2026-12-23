#!/bin/sh
# Boros (fixed-for-floating funding swaps): every market, matured ones too, hourly implied rate, plus the floating rate it settles on.
cd "$(dirname "$0")/data" && mkdir -p boros/o boros/f && cd boros
A="User-Agent: paper-research-reader"; B=https://api-boros.pendle.finance/apis
get() { curl -s --compressed -m 60 --retry 5 --retry-delay 20 --retry-all-errors -f -H "$A" "$1"; }
for m in true false; do tok=; while :; do
  get "$B/v1/markets?isMatured=$m&limit=100${tok:+&resumeToken=$tok}" > j.tmp; jq -c '.results[]' j.tmp; tok=$(jq -r '.resumeToken//empty' j.tmp); [ -z "$tok" ] && break; sleep 0.5
done; done > m.part && mv m.part markets.jsonl; wc -l markets.jsonl
jq -r '[.marketId,.imData.maturity,.metadata.fundingRateSymbol,.platform.name]|@tsv' markets.jsonl | while IFS="$(printf '\t')" read -r id mat sym plat; do
  [ -f o/$id.json ] || { get "$B/v1/markets/ohlcv?marketId=$id&timeFrame=1d&startTimestamp=1751328000&endTimestamp=1798000000" > o.part && mv o.part o/$id.json; sleep 0.4; }
done
echo done $(ls o | wc -l)
