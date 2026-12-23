cd "$(dirname "$0")"; P=../../../../../.venv/bin/python
cd lab_repro && $P -W ignore nest.py all && $P -W ignore nest.py new
cmp returns_miner_all.csv ../../alpha_miner/returns_miner_all.csv && echo "all: identical to the lab's file"; cmp returns_miner_new.csv ../../alpha_miner/returns_miner_new.csv && echo "new: identical"
cd ../lab_base && $P -W ignore bag.py all 1_150 0 && cmp data/bag_all_1_150_0.npy ../../alpha_miner/data/bag_all_1_150_0.npy && echo "bag identical"
FLOOR=1 $P -W ignore bag.py all 1_150 0
