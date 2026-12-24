#!/bin/sh
# Spot hourly bars after each fresh event: Binance first, KuCoin when Binance has none. One small request at a time.
cd "$(dirname "$0")/data"; mkdir -p fresh; while IFS="$(printf '\t')" read -r c a; do f=fresh/bn_${c}_$a.csv; g=fresh/kc_${c}_$a.csv
  [ -e $f ] || { curl -s -m 20 "https://data-api.binance.vision/api/v3/klines?symbol=${c}USDT&interval=1h&startTime=$a&limit=400" | jq -r 'if type=="array" then .[]|[.[0],.[1],.[7]]|@csv else empty end' | tr -d '"' > $f; sleep 0.4; }
  [ $(wc -l < $f) -gt 60 ] || [ -e $g ] || { curl -s -m 20 -A paper-research-reader "https://api.kucoin.com/api/v1/market/candles?type=1hour&symbol=${c}-USDT&startAt=$((a/1000))&endAt=$((a/1000+1440000))" | jq -r '.data[]?|[(.[0]|tonumber)*1000,.[1],.[6]]|@csv' | tr -d '"' > $g; sleep 0.5; }; done < fresh.tsv; echo done
