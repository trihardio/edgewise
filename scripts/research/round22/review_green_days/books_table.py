"""Print the table of books (file, place, gross, 2x return) that round 21's mix21.py holds, plus the state of the currency file."""
import sys; from pathlib import Path
import pandas as pd, numpy as np
RES=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(RES/"round21/portfolio"))
import mix21 as X
rows=[(n,v[1],v[2],v[3],v[4],v[5],v[6],v[7],v[0]) for n,v in X.ALL.items()]
T=pd.DataFrame(rows,columns="n pl g h c2 drag exp cur file".split()).set_index("n")
T.to_csv(Path(__file__).with_name("books_table.csv"))
print(T.to_string(max_colwidth=62))
e=pd.read_csv(X.M.L19.H/"data/ecb.csv",usecols=["CURRENCY"]).CURRENCY.unique(); print(e); print("BIG",X.BIG); print({k:v for k,v in X.M.CRASH.items()})
