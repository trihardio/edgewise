# The lab's own code on the corrected fact panel: c3_run.sh mask|drop. FLOOR=1: January picks stop before 1 January.
cd "$(dirname "$0")/lab_$1"; P="../../../../../.venv/bin/python -W ignore"; export FLOOR=1
s() { [ -f "data/s1_$1$4_150.npz" ] || $P s1.py $1 $2 1 150 $4 > /dev/null; }
b() { [ -f "data/bag_$1_$2_$3.npy" ] || $P bag.py $1 $2 $3 | grep mean; }
if [ "$2" = all ]; then
  s 1 12000 1; s 12 12000 1; for lo in 0 3000 6000 9000; do b all 1_150 $lo; b all 12_150 $lo; done; $P nest.py all
else
  s 2 8000 1 new; for t in 11 31 32; do s $t 12000 1 new; done
  b new 2new_150 0; b new 2new_150 3000; for t in 11new 31new 32new; do for lo in 0 3000 6000 9000; do b new ${t}_150 $lo; done; done; $P nest.py new
fi
