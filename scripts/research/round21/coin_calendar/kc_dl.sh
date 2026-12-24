#!/bin/sh
# KuCoin documented public announcement API, month by month, one request at a time
cd "$(dirname "$0")/data/kc"; s=1546300800
while [ $s -lt 1798000000 ]; do e=$((s+2592000)); k=1; n=1
  while [ $k -le $n ]; do f=${s}_$k.json; [ -s $f ] || { curl -s -m 30 -A paper-research-reader "https://api.kucoin.com/api/v3/announcements?currentPage=$k&pageSize=50&annType=latest-announcements&lang=en_US&startTime=${s}000&endTime=${e}000" > t.json; grep -q '"code":"200000"' t.json && mv t.json $f; sleep 0.8; }; [ -s $f ] && n=$(jq -r '.data.totalPage' $f); k=$((k+1)); done; s=$e; done
jq -r '.data.items[]|[.cTime,.annTitle,.annDesc]|@tsv' *_*.json | sort -u > all.tsv; wc -l all.tsv
