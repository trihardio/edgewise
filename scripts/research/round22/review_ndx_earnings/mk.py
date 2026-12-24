"""Makes sig2.py from sig.py: the same signals, but dead companies get the ticker of their own Form 4s, and a ticker is matched to a company by date."""
from pathlib import Path
H = Path(__file__).parent; s = (H / "sig.py").read_text()
a = '''X = pd.read_parquet(W / "m.parquet"); ix = {}
for i, s in enumerate(b["sym"]):
    if s and (s not in ix or b["last"][i] > b["last"][ix[s]]): ix[s] = i
'''
n = '''X = pd.read_parquet(W / "m.parquet")
U = Path(__file__).resolve().parents[2] / "round19/us_factory/data"; tk = pd.read_parquet(U / "tk.parquet"); tk["cik"] = tk.cik.astype(str).str.zfill(10); cx = {str(c): i for i, c in enumerate(b["cik"])}; tk["i"] = tk.cik.map(cx); tk = tk.dropna(subset=["i"]); tk["i"] = tk.i.astype(int); tk["tk"] = tk.tk.str.upper().str.replace(".", "-", regex=False)
tk = tk[b["sym"][tk.i] == ""].sort_values("n").drop_duplicates(["i"], keep="last")
rows = [(s, i) for i, s in enumerate(b["sym"]) if s] + list(zip(tk.tk, tk.i)); M = pd.DataFrame(rows, columns=["s", "i"]); M["last"] = b["last"][M.i]; ok = np.isfinite(b["P"]); M["first"] = np.where(ok.any(0), ok.argmax(0), 10**6)[M.i]
print("companies with a ticker", M.i.nunique(), "of", N, "of which from Form 4s", len(tk))
'''
c = '''X["i"] = X.s.map(ix); X = X.dropna(subset=["i"]); X["i"] = X.i.astype(int);'''
d = '''X = X.merge(M, on="s"); X = X[(X.t >= X["first"]) & (X.t <= X["last"])].sort_values("last").drop_duplicates(["s", "t"], keep="last").drop_duplicates(["i", "t"]); X["err"] = np.abs(X.p1600.fillna(X.p1559) / b["P"][X.t, X.i] - 1); X = X[~(X.err > .2)]; print("stock-days", len(X), "dead share", (b["last"][X.i] < T - 15).mean());'''
assert a in s and c in s
s = s.replace(a, n).replace(c, d).replace('"sig.parquet"', '"sig2.parquet"').replace('"lead.parquet"', '"lead2.parquet"'); (H / "sig2.py").write_text(s)
b = (H / "bk.py").read_text().replace('def load(): return pd.read_parquet(W / "sig.parquet")', 'def load(f="sig2"): return pd.read_parquet(W / f"{f}.parquet")'); (H / "bk.py").write_text(b)
