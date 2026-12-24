"""Bitfinex forced liquidations (true sides, 2019 on): the fresh proof of 'follow the forced side'."""
from base import *
N = {"IOT": "IOTA", "DSH": "DASH", "QTM": "QTUM", "DAT": "DATA", "STJ": "STORJ", "ALG": "ALGO", "ATO": "ATOM", "MNA": "MANA", "BCHN": "BCH", "BCHABC": "BCH", "EDO": "PNT", "AMP": "AMPL", "DOG": "DOGE", "UDC": "USDC"}
def base(s): s = s[1:].split(":")[0]; s = s[:-2] if s.endswith("F0") else (s if ":" in s else s); return s
def load():
    x = pd.concat([pd.read_parquet(f) for f in sorted((D / "bfx").glob("*.parquet"))]).drop_duplicates(); x = x[x.match == 0].drop_duplicates(["id", "t", "amt"])
    b = x.sym.str[1:]; b = b.where(b.str.contains(":"), b.str[:3] + ":" + b.str[3:]).str.split(":").str[0].str.replace("F0$", "", regex=True); x["coin"] = b.replace(N); x["day"] = pd.to_datetime(x.t, unit="ms").dt.normalize(); return x
if __name__ == "__main__":
    x = load(); P = Pan("2019-12-01"); print("rows", len(x), x.day.min().date(), x.day.max().date(), "coins", x.coin.nunique(), "in panel", x[x.coin.isin(P.coin)].coin.nunique())
    c = pd.DataFrame(P.c, P.idx, P.coin); c = c.loc[:, ~c.columns.duplicated()]
    k = x[x.coin.isin(P.coin)].groupby(["day", "coin"]).agg(l=("amt", lambda a: a[a > 0].sum()), s=("amt", lambda a: -a[a < 0].sum()), nl=("amt", lambda a: (a > 0).sum()), ns=("amt", lambda a: (a < 0).sum())).reset_index()
    ix = pd.date_range(x.day.min(), x.day.max() - pd.Timedelta(days=1)); pv = lambda q: k.pivot(index="day", columns="coin", values=q).reindex(ix).fillna(0.); l, s, nl, ns = (pv(q) for q in ("l", "s", "nl", "ns"))
    qv = pd.DataFrame(P.qv, P.idx, P.coin); qv = qv.loc[:, ~qv.columns.duplicated()].rolling(30, min_periods=10).median().reindex(ix)[l.columns]; cp = c.reindex(ix)[l.columns]; l, s = l * cp, s * cp; F = {}
    for n in (7, 14, 30, 60):
        a, b, na, nb = (q.rolling(n, min_periods=n // 2).sum() for q in (l, s, nl, ns)); ok = (na + nb) >= 1
        F[f"share{n}"] = -P.fact(((a - b) / (a + b)).where(ok)); F[f"cntshare{n}"] = -P.fact(((na - nb) / (na + nb)).where(ok)); F[f"vol{n}"] = -P.fact(((a - b) / qv).where(ok))
    U = {"100": P.uni(100)}; m = U["100"]; print("coins with a value, by year", pd.Series((m & ~np.isnan(F["share30"])).sum(1), P.idx).resample("YE").mean().round(0).to_dict())
    o = sweep(P, "follow_forced_side_bitfinex", F, U, Hs=(3, 7, 14, 28), a="2020-01-15", hows=("third", "rank"))
    end = ix[-1] + pd.Timedelta(days=2)
    for q in ("share14|100|third|14", "vol14|100|third|14", "vol30|100|third|14", "cntshare30|100|third|14"):
        y = o[q][:end]; print(q, {int(a): round(float(st(g)["sh"]), 1) for a, g in y.groupby(y.index.year)}, {k: round(float(v), 2) for k, v in st(y).items()})
