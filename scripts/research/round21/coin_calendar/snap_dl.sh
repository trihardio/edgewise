#!/bin/sh
# Snapshot.org public GraphQL: the 1,500 top-ranked spaces, then every proposal of the spaces listed in data/snap/spaces.txt. One request every 1.5 s.
cd "$(dirname "$0")/data/snap"; q(){ curl -s -m 40 --compressed -A paper-research-reader -H 'content-type: application/json' https://hub.snapshot.org/graphql -d "$1"; }
if [ "$1" = rank ]; then for s in $(seq 0 20 1480); do [ -s r$s.json ] || { q "{\"query\":\"{ ranking(first:20, skip:$s, where:{}){ items{ id name symbol proposalsCount votesCount followersCount coingecko verified } } }\"}" > t.json && mv t.json r$s.json; sleep 1.5; }; done; exit; fi
while read sp; do c=2000000000; k=0
  while :; do f=p_${sp}_$k.json; [ -s "$f" ] || { q "{\"query\":\"{ proposals(first:1000, orderBy:\\\"created\\\", orderDirection:desc, where:{space:\\\"$sp\\\", created_lt:$c}){ id title created start end type votes scores_total scores choices } }\"}" > t.json && grep -q '"proposals"' t.json && mv t.json "$f"; sleep 1.5; }
    [ -s "$f" ] || { echo "bad $sp"; break; }; n=$(jq '.data.proposals|length' "$f"); [ "$n" -ge 1000 ] || break; c=$(jq '.data.proposals[-1].created' "$f"); k=$((k+1)); done; done < spaces.txt; echo done
