#!/bin/sh
# Every Binance notice title with its release time (ms) and catalogue. Small requests, one at a time.
cd "$(dirname "$0")/data" && mkdir -p notice; A="User-Agent: paper-research-reader"
for c in 49 93 157 161 128 48; do [ -s notice/$c.tsv ] && continue; : > notice/part; p=1; tot=9999
  while [ $(( (p-1)*50 )) -lt $tot ]; do
    curl -s --compressed -m 40 --retry 5 --retry-delay 10 --retry-all-errors -f -H "$A" "https://www.binance.com/bapi/apex/v1/public/apex/cms/article/list/query?type=1&catalogId=$c&pageNo=$p&pageSize=50" > notice/j.tmp || break
    tot=$(jq '.data.catalogs[0].total // 0' notice/j.tmp); jq -r --arg c $c '.data.catalogs[]?.articles[]?|[$c,.releaseDate,.code,.title]|@tsv' notice/j.tmp >> notice/part; p=$((p+1)); sleep 0.6
  done; sort -u notice/part > notice/$c.tsv; echo $c $tot $(wc -l < notice/$c.tsv); done; rm -f notice/part notice/j.tmp; echo done
