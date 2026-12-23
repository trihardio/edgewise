#!/bin/sh
# Real prints around each shortable match: who hit the bid just before kick-off, who lifted the offer 3, 6 and 24 hours later. Binance public trades, 30-minute windows.
cd "$(dirname "$0")/data" && mkdir -p ticks
{ for t in PSG:2024-01-19 CITY:2024-01-19 ACM:2024-02-22 ASR:2024-04-10 ATM:2024-04-10 JUV:2024-04-10 SANTOS:2024-10-28; do cat espn/${t%%:*}_202[3-6].tsv | awk -F'\t' -v s=${t%%:*} -v d=${t##*:} '$3!~/Friendl/ && $9!~/POSTPONED|CANCEL|SCHEDULED|ABANDON/ && substr($2,1,10)>=d {print s"\t"$2"\t"$1}'; done
  awk -F'\t' '$1>="2024-01-19" {print "ALPINE\t"$1"T"substr($2,1,5)"Z\tf1"}' f1/*.tsv; } | sort -u | jq -R -r 'split("\t")|[.[0],((.[1]|sub("Z$";":00Z"))|fromdateiso8601),.[2]]|@tsv' | awk -F'\t' '$2<1797900000' > ticks/events.tsv
wc -l < ticks/events.tsv
while IFS="$(printf '\t')" read -r s k id; do
  f=ticks/$s-$k.tsv; [ -s $f ] && continue; : > ticks/part
  for h in 0 3 6 24; do
    a=$(( (k + h*3600 - (h==0)*600) * 1000 )); curl -s --compressed -m 40 --retry 4 "https://data-api.binance.vision/api/v3/aggTrades?symbol=${s}USDT&startTime=$a&endTime=$((a+1800000))&limit=1000" | jq -r --arg h $h --argjson a $a '.[]|[$h,((.T-$a)/1000|floor),.p,.q,(if .m then "S" else "B" end)]|@tsv' >> ticks/part
  done; echo "end" >> ticks/part; mv ticks/part $f
done < ticks/events.tsv
echo done $(ls ticks | wc -l)
