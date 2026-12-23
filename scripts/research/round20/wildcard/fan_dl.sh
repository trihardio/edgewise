#!/bin/sh
# Match calendar (ESPN, every competition of a club) and hourly fan-token bars (Binance public data). Small gzip requests, one at a time.
cd "$(dirname "$0")/data" && mkdir -p espn fan
for t in PSG:160 BAR:83 JUV:111 ACM:103 ATM:1068 ASR:104 CITY:382 LAZIO:112 PORTO:437 SANTOS:2674; do
  for y in 2019 2020 2021 2022 2023 2024 2025 2026; do
    f=espn/${t%%:*}_$y.tsv; [ -s $f ] && continue
    curl -s -L --compressed -m 60 --retry 4 -H "User-Agent: paper-research-reader" "https://site.api.espn.com/apis/site/v2/sports/soccer/all/teams/${t##*:}/schedule?season=$y" |
      jq -r --arg id "${t##*:}" '.events[]? | .competitions[0] as $c | ($c.competitors[]|select(.id==$id)) as $a | ($c.competitors[]|select(.id!=$id)) as $b | [.id,.date,.season.displayName,(.league.abbreviation//""),$a.homeAway,($a.score.value//-1),($b.score.value//-1),$b.team.displayName,($c.status.type.name)] | @tsv' > $f.part && mv $f.part $f
    sleep 0.3
  done
done
wc -l espn/*.tsv | tail -1
for s in PSG BAR JUV ACM ATM ASR CITY LAZIO PORTO SANTOS OG ALPINE CHZ BTC; do
  f=fan/$s.csv; [ -s $f ] && continue
  a=1577836800000; : > $f.part
  while :; do
    curl -s --compressed -m 60 --retry 4 "https://data-api.binance.vision/api/v3/klines?symbol=${s}USDT&interval=1h&startTime=$a&limit=1000" | jq -r '.[]|[.[0],.[1],.[2],.[3],.[4],.[7],.[8]]|@csv' | tr -d '"' > $f.k
    [ -s $f.k ] || break
    cat $f.k >> $f.part; b=$(tail -1 $f.k | cut -d, -f1); [ $(wc -l < $f.k) -lt 1000 ] && break; a=$((b+3600000))
  done
  rm -f $f.k; mv $f.part $f; echo $s $(wc -l < $f)
done
