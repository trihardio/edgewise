"""What is left of the forced-side book after the existing coin books and momentum."""
from base import *
import sys as _s
def rd(p): 
    y = pd.read_csv(p); y.columns = [c.lower() for c in y.columns]; return pd.Series(y.iloc[:, 1].to_numpy(float), pd.to_datetime(y.iloc[:, 0], utc=True, format="mixed").dt.tz_localize(None).dt.normalize())
B = {"flow_v2": "round19/flowbook/returns_flow_v2.csv", "flow_machine": "round19/flowbook/returns_flow_machine.csv"}
for r in ("round19", "round20", "round21"):
    for p in sorted((RS / r).glob("*/returns_*.csv")):
        n = p.stem.replace("returns_", "")
        if any(k in str(p) for k in ("ml_crypto", "big_money_lean.csv", "miner_all", "alpha_miner", "winner")): B[p.parent.name + "/" + n] = str(p.relative_to(RS))
def alpha(y, names=None):
    X = {k: rd(RS / v) for k, v in B.items() if names is None or k in names}; d = pd.DataFrame({"y": y, **X}).dropna(); w = d.rolling(7).sum().iloc[6::7]
    A = np.column_stack([np.ones(len(w)), w.drop(columns="y")]); b, *_ = np.linalg.lstsq(A, w.y, rcond=None); e = w.y - A @ b; se = (e.var(ddof=A.shape[1]) * np.linalg.inv(A.T @ A)[0, 0]) ** .5
    print(f"  alpha {b[0]*52*100:.1f}%/y t {b[0]/se:.2f} weeks {len(w)} betas", dict(zip(d.columns[1:], b[1:].round(2))))
if __name__ == "__main__":
    y = rd(_s.argv[1]); print(list(B))
    for k in B: print(k, "corr", round(pd.DataFrame({"a": y, "b": rd(RS / B[k])}).dropna().corr().iloc[0, 1], 2))
    alpha(y, ["flow_v2"]); alpha(y)
