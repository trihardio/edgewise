# every ClickHouse download of this lab, one after another; finished parts are skipped
A=scripts/research/round20/attention; PY=.venv/bin/python
$PY -u $A/fetch_8k.py
$PY -u $A/fetch_umb.py coin
$PY -u $A/fetch_wiki.py $A/data/red_us.csv $A/data/map_us_top.csv j en $A/data/wiki_us_top.parquet 90
$PY -u $A/fetch_wiki.py $A/data/red_idx_id.csv $A/data/map_idx_id.csv id id $A/data/wiki_idx_id.parquet 170
$PY -u $A/fetch_gh.py
$PY -u $A/prod_rank.py
$PY -u $A/prod_map.py
$PY -u $A/fetch_wiki.py $A/data/red_prod.csv $A/data/map_prod.csv id en $A/data/wiki_prod.parquet 220
