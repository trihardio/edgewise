cd "./scripts/research/round21/idx_fast_strength"; P=../../../../.venv/bin/python
$P -W ignore e1.py > out/e1.txt 2>&1; $P -W ignore final.py > out/final.txt 2>&1
for f in returns_vote_book_plus.csv returns_fast_vote_book.csv; do $P ../same.py $f; done > out/same.txt 2>&1
