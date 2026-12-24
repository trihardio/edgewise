#!/bin/sh
# The exchange's daily summaries 23 November 2021 to 22 December 2026 with the closing order queue (the app's own copy lacks it before late 2026). One plain request each 1.2 s; idx.id has no robots.txt.
cd "$(dirname "$0")/data/ss" || exit 1
d=20211122
while [ "$d" -lt 20261222 ]; do
  d=$(date -j -v+1d -f %Y%m%d "$d" +%Y%m%d); [ "$(date -j -f %Y%m%d "$d" +%u)" -gt 5 ] && continue; [ -s "$d.gz" ] && continue
  for k in 1 2 3; do c=$(curl -s -m 60 -A paper-research-reader -H "Accept-Encoding: gzip" -o tmp.part -w "%{http_code}" "https://www.idx.id/primary/TradingSummary/GetStockSummary?length=9999&start=0&date=$d"); [ "$c" = 200 ] && mv tmp.part "$d.gz" && break; echo "$d $c"; sleep 10; done
  sleep 1.2
done
echo done
