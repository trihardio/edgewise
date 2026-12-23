#!/bin/sh
# Every Pendle market ever listed (expired ones too), all chains: daily implied yield and size, then the daily USD bars of its principal token.
cd "$(dirname "$0")/data" && mkdir -p pendle && cd pendle
A="User-Agent: paper-research-reader"; B=https://api-v2.pendle.finance/core
get() { curl -s --compressed -m 60 --retry 5 --retry-delay 20 --retry-all-errors -f -H "$A" "$1"; }
if [ ! -s markets.tsv ]; then
  for c in $(get $B/v1/chains | jq -r '.chainIds[]'); do for k in active inactive; do
    get $B/v1/$c/markets/$k | jq -r --arg c $c --arg k $k '.markets[]|[$c,$k,.address,.name,.expiry[:10],.timestamp[:10],(.pt|sub("^[0-9]+-";"")),(.underlyingAsset|sub("^[0-9]+-";"")),.details.feeRate,.details.liquidity,(.categoryIds|join(","))]|@tsv'; sleep 0.4
  done; done > m.part && mv m.part markets.tsv
fi
wc -l markets.tsv
mkdir -p h p
while IFS="$(printf '\t')" read -r c k a n e s pt u r; do
  if [ ! -f h/$c-$a.tsv ]; then
    get "$B/v2/$c/markets/$a/historical-data?time_frame=day" | jq -r '.results[]?|[.timestamp[:10],.impliedApy,.underlyingApy,.tvl]|@tsv' > h.part; mv h.part h/$c-$a.tsv; sleep 0.35
  fi
  big=$(awk -F'\t' '$4>m{m=$4}END{print (m>1000000)}' h/$c-$a.tsv)
  if [ "$big" = 1 ] && [ ! -f p/$c-$a.tsv ]; then
    get "$B/v4/$c/prices/$pt/ohlcv?time_frame=day" | jq -r '.results|split("\n")[1:][]|split(",")|[(.[0]|tonumber|todate[:10])]+.[1:]|@tsv' > p.part; mv p.part p/$c-$a.tsv; sleep 0.35
  fi
done < markets.tsv
echo done $(ls h | wc -l) $(ls p | wc -l)
