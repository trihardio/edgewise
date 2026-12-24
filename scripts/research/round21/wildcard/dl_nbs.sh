#!/bin/zsh
# NBM station text (official NOAA bucket) by byte range: dl_nbs.sh CYCLE FROM TO "STATIONS" -> data/nbs/<cycle>_<station>.txt
# Keeps the date line, UTC, TXN, XND, TMP, TSD. The station list moves a little between days, so the last good offset is tried first, then a search.
cd "${0:A:h}/data/nbs"; export LC_ALL=C; cy=$1; B=https://noaa-nbm-grib2-pds.s3.amazonaws.com; st=(${=4}); typeset -A off; ff=(-s -m 60 --retry 3 -A paper-research-reader)
d=$2; while [[ $d < $3 ]]; do
  u=$B/blend.$d/$cy/text/blend_nbstx.t${cy}z
  for s in $st; do o=${cy}_$s.txt; [[ -f $o ]] && grep -q "^#$d" $o && continue
    got=""; if [[ -n ${off[$s]} ]]; then r=$((off[$s]-6500)); x=$(curl $ff -D .h_$cy -r $r-$((off[$s]+9700)) $u); if grep -q "^ $s  " <<< "$x"; then got=1; fi; grep -q " 404" .h_$cy && { echo "$d $s missing"; continue; }; fi
    if [[ -z $got ]]; then lo=0; hi=$(curl $ff -I $u | awk 'tolower($1)=="content-length:"{print $2+0}'); [[ -z $hi || $hi -lt 100000 ]] && { echo "$d $s missing"; continue; }
      while (( hi-lo > 12000 )); do mid=$(((lo+hi)/2)); n=$(curl $ff -r $mid-$((mid+6600)) $u | awk '/NBM V/{print $1; exit}'); if [[ -z $n || $n < $s ]]; then lo=$mid; else hi=$mid; fi; done
      r=$lo; ((r>3000)) && r=$((r-3000)); x=$(curl $ff -D .h_$cy -r $r-$((hi+9700)) $u); grep -q "^ $s  " <<< "$x" || { echo "$d $s not found"; continue; }
    fi
    p=$(grep -b "^ $s  " <<< "$x" | head -1 | cut -d: -f1); off[$s]=$((r+p))
    { echo "#$d $(grep -i '^last-modified' .h_$cy | tr -d '\r' | cut -d' ' -f2-)"; awk -v s=$s '$1==s&&/NBM V/{k=1;print;next} /NBM V/{k=0} k&&/^ (DT|UTC|TXN|XND|TMP|TSD) /' <<< "$x"; } >> $o
  done
  d=$(date -j -v+1d -f %Y%m%d $d +%Y%m%d)
done; echo done $cy $2 $3
