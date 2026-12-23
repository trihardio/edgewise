#!/bin/sh
# Texts of the network upgrade and hard fork notices (the date of the upgrade stands inside). Slow: the site answers 429 when hurried.
cd "$(dirname "$0")/data/notice" && mkdir -p body; A="User-Agent: paper-research-reader"
cat 48.tsv 49.tsv 93.tsv 157.tsv 161.tsv | grep -iE "network upgrade|hard fork|mainnet" | grep -E "\([A-Z0-9]+\)" | grep -viE "has completed|completes|completed" | awk -F'\t' '!s[$3]++ && $2>1580000000000' > upw.tsv; wc -l < upw.tsv
while IFS="$(printf '\t')" read -r c t code title; do f=body/$code.txt; [ -s $f ] && continue
  curl -s --compressed -m 40 --retry 6 --retry-delay 45 --retry-all-errors -f -H "$A" "https://www.binance.com/bapi/composite/v1/public/cms/article/detail/query?articleCode=$code" > b.tmp && jq -r -f ../../body.jq b.tmp > body/part && mv body/part $f; sleep 1.8
done < upw.tsv; rm -f b.tmp; echo done $(ls body | wc -l)
