#!/bin/sh
# 10-year local yields, two economies a call, one year a call (ten at once times out)
cd "$(dirname "$0")/data/asia" || exit 1
for p in KR%5ETH MY%5EPH CN%5EVN SG%5EHK JP%5EUS; do for y in $(seq 2006 2026); do f="$p-$y.csv"; [ -s "$f" ] && continue
curl -s -m 90 -A paper-research-reader -o "$f" "https://asianbondsonline.adb.org/downloads/standard_download_csv_v2.php?code=Int_rate_spread_10yrB&economies=$p&years=$y"; sleep 1.5; done; done; echo done
