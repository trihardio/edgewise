"""Are the sides right? Longs are forced out on falling days, so (long minus short) share must move against the day's return on every venue in every year."""
from base import *
P = Pan("2020-01-01"); x = pd.read_parquet(D / "td.parquet"); r = pd.DataFrame(P.c / P.o - 1, P.idx, P.coin); r = r.loc[:, ~r.columns.duplicated()].stack().rename("r"); r.index.names = ["day", "c"]
x = x.merge(r.reset_index(), on=["day", "c"]); x["share"] = (x.l - x.s) / (x.l + x.s); mk = x.groupby("day").r.transform("median"); x["rx"] = x.r - mk
g = x.groupby(["ex", x.day.dt.year]); print(g.apply(lambda d: d.share.corr(d.r, method="spearman")).unstack().round(2).to_string()); 
big = x[x.r.abs() > .05]; print("share of coins where the side agrees with a move over 5%\n", big.assign(ok=np.sign(big.share) == -np.sign(big.r)).groupby(["ex", big.day.dt.year]).ok.mean().unstack().round(2).to_string())
by = x[x.ex == "bybit"]; print(by.groupby("day").apply(lambda d: d.share.corr(d.r, method="spearman")).round(2).tolist())
print("Binance against Bybit, same coin and day, rank corr of the share by year", x.pivot_table(index=["day", "c"], columns="ex", values="share")[["binance-futures", "bybit"]].dropna().groupby(lambda i: i[0].year).apply(lambda d: d.iloc[:, 0].corr(d.iloc[:, 1], method="spearman")).round(2).to_dict())
