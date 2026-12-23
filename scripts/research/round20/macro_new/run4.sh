P=../../../../.venv/bin/python
for s in f_gem t_ng3 t_river p_wasde t_wasde t_lead; do $P $s.py > out/$s.txt 2>&1; echo $s $? >> out/run4.log; done
export K=2; for s in t_ng3 t_river t_wasde t_lead t_fx6; do $P $s.py > out/$s.2x.txt 2>&1; echo 2x $s $? >> out/run4.log; done; unset K
for s in t_carrycheck t_cew mix2; do $P $s.py > out/$s.txt 2>&1; echo $s $? >> out/run4.log; done
