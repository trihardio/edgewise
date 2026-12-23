#!/bin/sh
# Texts of coin promotions (trading tournaments, prizes, CreatorPad), from the notice titles in notice/*.tsv; coins are matched with awk against the perp panel's names (promo_match.awk).
cd "$(dirname "$0")/data/notice" && mkdir -p body; A="User-Agent: paper-research-reader"
cat 93.tsv 49.tsv 48.tsv 157.tsv 161.tsv | grep -iE "competition|tournament|trade .*(share|win|earn)|trade to share|traders league|trading challenge|creatorpad|token voucher|promo|learn & earn|prize pool|grab a share" | grep -viE "BUSD|dual investment|binance pay|concluded|have now" > c0.tsv
awk -v S=syms.txt -f ../../promo_match.awk c0.tsv | awk -F'\t' '!s[$3]++ && $2>1580000000000' > c1.tsv; { grep -iE "competition|tournament|trade " c1.tsv; cat c1.tsv; } | awk -F'\t' '!s[$3]++' > promo.tsv; wc -l < promo.tsv
while IFS="$(printf '\t')" read -r c t code title; do f=body/$code.txt; [ -s $f ] && continue
  curl -s --compressed -m 40 --retry 8 --retry-delay 30 --retry-all-errors -f -H "$A" "https://www.binance.com/bapi/composite/v1/public/cms/article/detail/query?articleCode=$code" > p.tmp && jq -r -f ../../body.jq p.tmp > body/ppart && mv body/ppart $f; sleep 2.5
done < promo.tsv; rm -f p.tmp; echo done $(ls body | wc -l)
