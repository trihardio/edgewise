import sys; sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"nq_day"))
import system as S
from nb import sh
R=S.table(["RTY","DOW"]); print({c:(round(sh(R[c]),2),round(sh(R[c]["2023":]),2)) for c in R})
A=S.table(["NQ","ES","RTY","DOW"]); r,w=S.chain(A); from lib import stats; print("four markets",stats(r)); print(w.to_string())
