"""Today's OKX loan limits per coin for a basic account, in dollars, and what the higher account levels multiply them by -> data/okx_quota.csv"""
import dl, pandas as pd, eng as E
q = dl.js("https://www.okx.com/api/v5/public/interest-rate-loan-quota")["data"][0]
p = {x["instId"][:-5]: float(x["last"]) for x in dl.js("https://www.okx.com/api/v5/market/tickers?instType=SPOT")["data"] if x["instId"].endswith("-USDT")}
d = pd.DataFrame([(x["ccy"], float(x["quota"]), float(x["quota"]) * p.get(x["ccy"], float("nan")), float(x["rate"]) * 365 * 24) for x in q["basic"]], columns=["coin", "quota", "usd", "rate"])
d.to_csv(E.D / "okx_quota.csv", index=False)
print("levels", [(x["level"], x["loanQuotaCoef"]) for x in q["vip"] + q["regular"]])
h = {f.stem for f in (E.D / "borrow").glob("*.parquet")}; z = d[d.coin.isin(h)]; print(len(d), "coins;", len(z), "in the study, limit $ quantiles 10/50/90", z.usd.quantile([.1, .5, .9]).round().tolist())
print(z[z.coin.isin("BARD AXS BERA KAITO MOVE LPT API3 BIO AVNT ANIME ENA ZRO TRUMP HUMA".split())].round(2).to_string(index=False))
