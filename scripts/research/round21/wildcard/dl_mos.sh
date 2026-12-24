#!/bin/zsh
# station forecasts (max/min only) from the IEM archive: dl_mos.sh MODEL STATION FROMYEAR
cd "${0:A:h}/data"; mkdir -p mos; m=$1; s=$2
for y in {$3..2026}; do for q in 01 04 07 10; do
  case $q in 01) e=$y-04-01;; 04) e=$y-07-01;; 07) e=$y-10-01;; 10) e=$((y+1))-01-01;; esac
  [[ $y-$q < 2021-07 || $y-$q-01 > 2026-12-24 ]] && continue
  f=mos/${m}_${s}_$y$q.csv; [[ -s $f ]] && continue
  curl -s -m 180 --retry 4 --limit-rate 2M -A paper-research-reader "https://mesonet.agron.iastate.edu/cgi-bin/request/mos.py?station=$s&model=$m&sts=$y-$q-01T00:00Z&ets=${e}T00:00Z&format=csv" |
  awk -F, 'NR==1{for(i=1;i<=NF;i++)c[$i]=i; n=(("txn" in c)?c["txn"]:c["n_x"]); d=c["xnd"]; print "run,ft,x,sd"; next} $n!=""{print $1","$2","$n","(d?$d:"")}' > $f.part && mv $f.part $f; sleep .3
done; done; echo $m $s $(cat mos/${m}_${s}_*.csv | wc -l)
