"""Round 21's frozen petrol law on jobless claims, airport passengers and Truflation: its own law.py, quotes from this lab."""
import sys, pathlib, runpy
from lib import R21
import law, pandas as pd, numpy as np
H = pathlib.Path(__file__).resolve().parent; real = pd.read_csv
law.pd.read_csv = lambda f, **k: real(str(f).replace(str(R21), str(H)), **k)  # quotes from bets/data/pk, market lists stay round 21's
pre = law.prep; law.prep = lambda q, k: pre(q, k) if ((q.k == k) & (q.ask < 1) & (q.bid > 0) & (q.ask - q.bid < .3) & q.u1.notna()).any() else q[:0]  # law.py stops on an hour without rows
s = sys.argv[1]; src = open(R21 / "law.py", encoding="utf-8").read().split('if __name__ == "__main__":')[1]; ns = vars(law); sys.argv = ["law.py", *s.split(",")]; import textwrap; exec(textwrap.dedent(src), ns)
