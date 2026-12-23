#!/bin/sh
# Floating rate each Boros market settles on, 8-hour averages; the API gives 200 rows a call, so walk through time.
cd "$(dirname "$0")/data/boros"; A="User-Agent: paper-research-reader"; B=https://api-boros.pendle.finance/apis
jq -r '[.platform.name,.metadata.underlyingSymbol]|@tsv' markets.jsonl | grep -v "^HL-" | sort | uniq -c | sort -rn | awk '$1>=2{print $2"\t"$3}' | while IFS="$(printf '\t')" read -r ex s; do
  [ -f "f/$ex-$s.tsv" ] && continue; : > f.part; a=1751328000
  while [ $a -lt 1798000000 ]; do e=$((a+28800*195)); curl -s --compressed -m 60 --retry 5 --retry-delay 10 --retry-all-errors -H "$A" "$B/v1/markets/historical-underlying-apr?assetSymbol=$(printf %s "$s" | jq -sRr @uri)&exchange=$ex&timeFrame=28800&startTimestamp=$a&endTimestamp=$e" | jq -r '.results[]?|[.periodStartTimestamp,.underlyingApr]|@tsv' >> f.part; a=$e; sleep 0.4; done
  sort -n -u f.part > "f/$ex-$s.tsv"; done; wc -l f/*.tsv | tail -1
