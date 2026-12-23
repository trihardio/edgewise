#!/bin/sh
# Same windows for matches older than the API keeps (before Dec 2024): Binance's daily trade files, about 100 KB each.
cd "$(dirname "$0")/data" && mkdir -p ticks/z
while IFS="$(printf '\t')" read -r s k id; do
  f=ticks/$s-$k.tsv; [ -s $f ] && [ "$(wc -l < $f)" -gt 1 ] && continue; [ $k -gt 1736000000 ] && continue; : > ticks/part2
  for h in 0 3 6 24; do
    a=$((k + h*3600 - (h==0)*600)); d=$(date -u -r $a +%Y-%m-%d); z=ticks/z/$s-$d.csv
    [ -f $z ] || { curl -s -f -m 60 --retry 3 -o ticks/z/t.zip "https://data.binance.vision/data/spot/daily/aggTrades/${s}USDT/${s}USDT-aggTrades-$d.zip" && unzip -p ticks/z/t.zip > $z; }
    [ -f $z ] && awk -F, -v h=$h -v a=$a 'NR>1||$1+0>0{t=$6/1000; if(t>1e11)t/=1000; if(t>=a&&t<a+1800) printf "%s\t%d\t%s\t%s\t%s\n",h,t-a,$2,$3,(tolower($7)=="true"?"S":"B")}' $z >> ticks/part2
  done; echo end >> ticks/part2; mv ticks/part2 $f
done < ticks/events.tsv
rm -rf ticks/z; echo done2
