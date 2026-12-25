"""4-hour bars of the five coins that died in December, added to h4.parquet; their last close stands after the end."""
import env, pandas as pd
D = env.HERE / "data"; H = pd.read_parquet(D / "h4.parquet"); DEAD = ["HEIUSDT", "MOVRUSDT", "PNUTUSDT", "GUAUSDT", "LYNUSDT"]
for s in DEAD:
    r = env._real("https://fapi.binance.com/fapi/v1/klines", symbol=s, interval="4h", startTime=1795824000000, endTime=1798158239999, limit=200); r = [q for q in r if float(q[7]) > 0]
    x = pd.Series({int(q[0]): float(q[1]) for q in r}); x.loc[int(r[-1][0]) + 4 * 3600000] = float(r[-1][4]); H[s] = x.reindex(H.index.union(x.index)).ffill().reindex(H.index); print(s, len(x), pd.to_datetime(x.index[-1], unit="ms"), x.iloc[0], x.iloc[-1])
H.to_parquet(D / "h4.parquet"); print(H.shape)
