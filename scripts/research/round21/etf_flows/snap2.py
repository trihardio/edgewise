"""Rolling proof of the snapback: every January pick market, trigger, side and entry from earlier years only."""
from roll import *
C = pd.read_parquet(D / "real_close.parquet").reindex(IX); Oa = pd.read_parquet(D / "real_open.parquet").reindex(IX); r = C[U].pct_change(fill_method=None); need = P["reb"].shift(1)[U] * r; g = -np.sign(r)
Q = {"need": need.abs().rolling(250, min_periods=100).rank(pct=True), "move": r.abs().rolling(250, min_periods=100).rank(pct=True)}
def grid(entry, users, trig):
    o_ = {}; en = C[U] if entry == "close" else Oa[U].shift(-1)
    for h in (1, 3):
        fw = (C[U].shift(-h) / en - 1) / h
        for tg, th, side in itertools.product(trig, (.8, .9, .95), ("both", "buy", "short")):
            m = (Q[tg] > th) & (True if side == "both" else (r < 0) if side == "buy" else (r > 0)); w = (g * m).rolling(h).sum().clip(-1, 1) if h > 1 else g * m
            for u in users: d1 = C[u].shift(-1) / en[u] - 1 if h == 1 else C[u].shift(-1) / C[u] - 1; x = w[u] * d1 - w[u].diff().abs() * 5e-4 * (1 if h > 1 else 0) - (w[u].abs() * 1e-3 if h == 1 else 0) - w[u].clip(upper=0).abs() * BORROW; o_[f"{u}|{tg}|{th}|{side}|{h}"] = x
    return pd.DataFrame(o_).fillna(0)["2008":"2026-12-17"]
stk = SEC + IDX + CTY
for entry in ("close", "open"):
    for nm, users, trig in (("all markets", U, ("need", "move")), ("stock families", stk, ("need", "move")), ("stock, need only", stk, ("need",)), ("SEM only", ["SEM"], ("need", "move")), ("SEM need only", ["SEM"], ("need",))):
        if entry == "open": B_ = grid(entry, users, trig); B_ = B_[[c for c in B_ if c.endswith("|1")]]
        else: B_ = grid(entry, users, trig)
        for k in (5, 10):
            out = []
            for y in range(2012, 2027): p_ = B_[:f"{y-1}"]; q = (p_.mean() / p_.std()).nlargest(k).index; out.append(B_.loc[str(y), q].mean(axis=1))
            x = pd.concat(out); print(entry, nm, "top", k, st(x), "alpha to SMH", nw(x, (C.SEM.shift(-1) / C.SEM - 1).reindex(x.index))[:2], "12-18/19-26", st(x[:"2018"])["sharpe"], st(x["2019":])["sharpe"], "| 2026 pick", list(q[:2]))
