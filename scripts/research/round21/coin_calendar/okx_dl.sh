#!/bin/sh
# OKX documented public announcement API, every type, every page, one request at a time
cd "$(dirname "$0")/data/okx"
for t in announcements-deposit-withdrawal-suspension-resumption announcements-trading-updates announcements-others announcements-delistings announcements-new-listings announcements-earn-and-loan latest-events announcements-jumpstart; do n=1; k=1
  while [ $k -le $n ]; do [ -s ${t}_$k.json ] || { curl -s -m 30 -A paper-research-reader "https://www.okx.com/api/v5/support/announcements?annType=$t&page=$k" > t.json; grep -q '"code":"0"' t.json && mv t.json ${t}_$k.json; sleep 1; }; [ -s ${t}_$k.json ] && n=$(jq -r '.data[0].totalPage' ${t}_$k.json); k=$((k+1)); done; done
jq -r '.data[0].details[]|[.annType,.pTime,.businessPTime,.title,.url]|@tsv' *_*.json | sort -u > all.tsv; wc -l all.tsv
