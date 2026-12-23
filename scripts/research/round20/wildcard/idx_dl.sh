#!/bin/sh
# IDX daily summary with the exchange's coded remarks (special notations, monitoring board), closes and values. One small request a day.
cd "$(dirname "$0")/data" && mkdir -p idx
t=$(date -u +%s); d=1625529600
while [ $d -lt $t ]; do
  n=$(date -u -r $d +%Y%m%d); w=$(date -u -r $d +%u)
  if [ $w -lt 6 ] && [ ! -f idx/$n.tsv ]; then
    curl -s -f -m 60 --retry 4 --retry-delay 10 --compressed -H "User-Agent: paper-research-reader" "https://www.idx.id/primary/TradingSummary/GetStockSummary?length=9999&start=0&date=$n" | jq -r '.data[]?|[.StockCode,.Remarks,.Previous,.OpenPrice,.High,.Low,.Close,.Volume,.Value,.Frequency,.Bid,.Offer,.ListedShares,.NonRegularValue]|@tsv' > idx/part && mv idx/part idx/$n.tsv
    sleep 0.4
  fi
  d=$((d+86400))
done; echo done $(ls idx | wc -l)
