#!/bin/sh
# Every Bybit announcement with its release, start and end time (official public API, 50 a page).
cd "$(dirname "$0")/data" && mkdir -p bybit; A="User-Agent: paper-research-reader"
for t in latest_activities new_crypto maintenance_updates latest_bybit_news product_updates delistings other; do [ -s bybit/$t.tsv ] && continue; : > bybit/part; p=1; tot=9999
  while [ $(( (p-1)*50 )) -lt $tot ]; do curl -s --compressed -m 40 --retry 5 --retry-delay 10 --retry-all-errors -f -H "$A" "https://api.bybit.com/v5/announcements/index?locale=en-US&type=$t&page=$p&limit=50" > bybit/j.tmp || break
    tot=$(jq '.result.total // 0' bybit/j.tmp); jq -r --arg t $t '.result.list[]?|[$t,.dateTimestamp,.startDateTimestamp,.endDateTimestamp,(.tags|join(",")),.title,(.description[0:300]),.url]|@tsv' bybit/j.tmp >> bybit/part; p=$((p+1)); sleep 0.5; done
  sort -u bybit/part > bybit/$t.tsv; echo $t $tot $(wc -l < bybit/$t.tsv); done; rm -f bybit/part bybit/j.tmp; echo done
