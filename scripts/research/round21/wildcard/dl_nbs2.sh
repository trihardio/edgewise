#!/bin/zsh
# Fast version of dl_nbs.sh: 20 days at a time over one connection with the last good offsets; days that miss get a new search.
cd "${0:A:h}/data/nbs"; export LC_ALL=C; cy=$1; B=https://noaa-nbm-grib2-pds.s3.amazonaws.com; st=(${=4}); typeset -A off; ff=(-s -m 60 --retry 3 -A paper-research-reader); T=$(mktemp -d); O=.off_$cy
[[ -f $O ]] && while read -r s v; do off[$s]=$v; done < $O
take() { # day station file headerfile start -> append block, remember the offset
  local p=$(grep -a -b "^ $2  " $3 | head -1 | cut -d: -f1); [[ -z $p ]] && return 1; off[$2]=$(($5+p))
  { echo "#$1 $(grep -ai '^last-modified' $4 | tail -1 | tr -d '\r' | cut -d' ' -f2-)"; awk -v s=$2 '$1==s&&/NBM V/{k=1;print;next} /NBM V/{k=0} k&&/^ (DT|UTC|TXN|XND|TMP|TSD) /' $3; } >> ${cy}_$2.txt; }
again() { [[ -z ${off[$2]} ]] && return 1; local r=$((off[$2]-60000)); curl $ff -D $T/sh -r $r-$((r+125000)) $B/blend.$1/$cy/text/blend_nbstx.t${cy}z -o $T/sx; take $1 $2 $T/sx $T/sh $r; }
search() { local u=$B/blend.$1/$cy/text/blend_nbstx.t${cy}z lo=0 hi mid n r; hi=$(curl $ff -I $u | awk 'tolower($1)=="content-length:"{print $2+0}'); [[ -z $hi || $hi -lt 100000 ]] && { echo "$1 $2 missing"; return; }
  while (( hi-lo > 12000 )); do mid=$(((lo+hi)/2)); n=$(curl $ff -r $mid-$((mid+6600)) $u | awk '/NBM V/{print $1; exit}'); if [[ -z $n || $n < $2 ]]; then lo=$mid; else hi=$mid; fi; done
  r=$((lo>3000?lo-3000:0)); curl $ff -D $T/sh -r $r-$((hi+9700)) $u -o $T/sx; take $1 $2 $T/sx $T/sh $r || echo "$1 $2 not found"; }
d=$2; while [[ $d < $3 ]]; do
  days=(); for i in {1..20}; do [[ $d < $3 ]] && days+=($d); d=$(date -j -v+1d -f %Y%m%d $d +%Y%m%d); done
  typeset -A at; at=(); : > $T/k
  for x in $days; do for s in $st; do grep -qs "^#$x" ${cy}_$s.txt && continue; at[$x$s]=-1; [[ -n ${off[$s]} ]] || continue; r=$((off[$s]-34000)); at[$x$s]=$r
    print "next\nurl = \"$B/blend.$x/$cy/text/blend_nbstx.t${cy}z\"\nrange = \"$r-$((r+72000))\"\noutput = \"$T/$x$s\"\ndump-header = \"$T/h$x$s\"\nsilent\nfail\nretry = 3\nmax-time = 60\nuser-agent = \"paper-research-reader\""; done; done | sed 1d > $T/k
  for x in $days; do for s in $st; do grep -qs "^#$x" ${cy}_$s.txt || at[$x$s]=${off[$s]:+$((off[$s]-34000))}; done; done
  [[ -s $T/k ]] && curl -K $T/k
  for x in $days; do for s in $st; do grep -qs "^#$x" ${cy}_$s.txt && continue; [[ -s $T/$x$s ]] && take $x $s $T/$x$s $T/h$x$s ${at[$x$s]} || { mv_=1; again $x $s || search $x $s; }; done; [[ -n $mv_ ]] && { mv_=""; d=$(date -j -v+1d -f %Y%m%d $x +%Y%m%d); break; }; done
  : > $O; for s in ${(k)off}; do echo $s ${off[$s]} >> $O; done; rm -f $T/2*(N) $T/h2*(N); echo upto $d
done; echo done $cy $2 $3
