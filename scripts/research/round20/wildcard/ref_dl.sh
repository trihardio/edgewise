#!/bin/sh
# ETH and BTC reference: daily spot bars and perp funding stamps from Binance (small).
cd "$(dirname "$0")/data" && mkdir -p ref
for s in ETHUSDT BTCUSDT; do
  for a in 1640995200000 1727395200000; do curl -s --compressed -m 60 --retry 4 "https://data-api.binance.vision/api/v3/klines?symbol=$s&interval=1d&startTime=$a&limit=1000" | jq -r '.[]|[.[0],.[1],.[4]]|@tsv' | tr -d '"'; done > ref/$s.tsv
  a=1640995200000; : > ref/$s.fund; while :; do curl -s --compressed -m 60 --retry 4 "https://fapi.binance.com/fapi/v1/fundingRate?symbol=$s&startTime=$a&limit=1000" | jq -r '.[]|[.fundingTime,.fundingRate]|@tsv' > ref/k; [ -s ref/k ] || break; cat ref/k >> ref/$s.fund; n=$(wc -l < ref/k); a=$(($(tail -1 ref/k | cut -f1)+1)); [ $n -lt 1000 ] && break; sleep 0.5; done
done; rm -f ref/k; wc -l ref/*
