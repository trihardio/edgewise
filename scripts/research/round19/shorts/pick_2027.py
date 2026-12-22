"""January pick for 2027: the lab's 360 versions and its yearly choice (wf.py, wfr.py) with December 1-21, 2026 added.
December: coins born since August from h1_dec.npy (dec2.py), hedge from flowbook/data/dec_bars.parquet and dec_fund.parquet."""
import itertools
import wf
from wf import *
F = HERE.parent/"flowbook/data"; END = "2026-12-21"
dec = Data("h1_dec.npy", "h1_dec_meta.csv").coins
for k in ("LONGXIAUSDT", "IDOLUSDT", "OROCHIUSDT"): del dec["bybit:"+k]    # on Binance long before Bybit: outside the rule's universe
have = {k.replace("bybitE:", "bybit:"): k for k in D.coins}
for k, v in dec.items(): D.coins[have.get(k, k)] = v
wf.t = table(D); first = wf.t.groupby("key").day.min(); wf.t = wf.t[~wf.t.key.isin(first[first <= 18263+3].index)]; wf.t["lead"] = wf.t.key.map(lead).fillna(0)
# hedge as in base.Lab: 60 most traded (30-day mean, days before) coins older than 180 days, majors out; Binance names only in December
c = pd.read_parquet(D17/"close.parquet"); q = pd.read_parquet(D17/"qv.parquet")
b = pd.read_parquet(F/"dec_bars.parquet"); f = pd.read_parquet(F/"dec_fund.parquet"); f = f.f.groupby([f.index.get_level_values(0), f.index.get_level_values(1).floor("D")]).sum().unstack(0)
n = lambda x: x.rename(columns=lambda s: f"binance:{s}")
cc = pd.concat([c, n(b.close.unstack(0))]).astype(float); qq = pd.concat([q, n(b.qv.unstack(0))]).astype(float)
nob = [x for x in cc if lib.coin_class(x.split(":")[1]) != "major"]
liq = qq.rolling(30, min_periods=20).mean().shift().where((cc.notna().cumsum().shift() > 180) & cc.shift().notna())
print("Bybit-only names in the 60 on Nov 30:", sum(k.startswith("bybit") for k in liq.loc["2026-11-30", nob].nlargest(60).index))
r = (cc/cc.shift()-1)["2026-12-01":]; top = liq.loc["2026-12-01":, nob].rank(axis=1, ascending=False) <= 60
fu = n(f).reindex(index=r.index, columns=cc.columns); print("basket coin-days without funding:", int((top & fu[nob].isna()).sum().sum()))
net = r-fu.fillna(0); mix = (net["binance:BTCUSDT"]+net[nob].where(top).mean(axis=1))/2
print("December: BTC %.3f basket %.3f" % ((1+net["binance:BTCUSDT"]).prod()-1, (1+net[nob].where(top).mean(axis=1)).prod()-1))
M27 = pd.concat([H.mix[:"2026-11-30"], mix.tz_localize(H.index.tz) if mix.index.tz is None else mix])
old = pd.read_pickle(HERE/"out/wf.pkl"); res = {}
for g in itertools.product(WI, FI, DI, EX, (0, 1)):
    T, M = trades(*g); res[g] = book(T, M, .01, .1, 1., M27, 1.5, end=END)
print("largest change before December:", max(abs(res[g][:"2026-11-30"]-old[g][:"2026-11-30"]).max() for g in res))
s = pd.Series({k: (lambda v: v.mean()/v.std()*365**.5)(x["2020-10-01":END]) for k, x in res.items()}).sort_values(ascending=False)
print(s.head(8).round(3).to_string())
for g in s.index[:5]: print(g, "December %.2f%%" % (((1+res[g]["2026-12-01":]).prod()-1)*100))
