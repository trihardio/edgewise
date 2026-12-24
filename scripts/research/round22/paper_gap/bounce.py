"""Failed-bounce signals since the account began, from own bars and own indicator code, against the ledger."""
import env, numpy as np, pandas as pd
env.patch()
B = "https://fapi.binance.com/fapi/v1"; H = 3600
K = pd.read_parquet(env.HERE / "data/days.parquet"); K["day"] = pd.to_datetime(K.t, unit="ms")
qv = K.pivot(index="day", columns="sym", values="qv")
from lemma.forwardtest import flow_book as fb
coins = set(fb.coins()) - {"BTCUSDT"}
qv = qv[[c for c in qv if c in coins]]
rows, trig = [], []
for bar in range(1797955200, 1798084800 + 1, 4 * H):           # 22 Dec 16:00 to 24 Dec 04:00 UTC
    day = pd.Timestamp(bar, unit="s").floor("D"); q = qv[qv.index < day].tail(30)
    med = q.median().where(q.notna().sum() == 30); med = med[med >= 2e6].rank(ascending=False); top = med[med <= 40].sort_values()
    for s, r in top.items():
        k = env.get(f"{B}/klines", symbol=s, interval="4h", limit=1000, endTime=1798084800000 - 1)
        c = np.array([float(x[4]) for x in k]); t = np.array([x[0] // 1000 for x in k]); n = int(np.searchsorted(t, bar - 4 * H)) + 1
        if t[n - 1] != bar - 4 * H: print("no bar", s, bar); continue
        c = c[:n]
        up = dn = None; rsi = []
        d = np.diff(c); u, w = np.clip(d, 0, None), np.clip(-d, 0, None)
        a = b = 0.0
        for i in range(len(d)):                               # Wilder from the first change
            a, b = (u[0], w[0]) if i == 0 else (a + (u[i] - a) / 14, b + (w[i] - b) / 14)
            if i >= len(d) - 2: rsi.append(100 - 100 / (1 + a / max(b, 1e-12)))
        e = c[0]
        for x in c[1:]: e += (x - e) * 2 / 201
        if c[-1] < e and rsi[1] < 60 <= rsi[0] and n >= 200: trig.append((pd.Timestamp(bar, unit="s").strftime("%d %H:%M"), s, int(r), round(rsi[0], 1), round(rsi[1], 1), round(c[-1] / e - 1, 3)))
print("own signals:", *trig, sep="\n  ")
L = env.ledger("bounce_short")
print("ledger:", *[(pd.Timestamp(p["hour"] * 3600, unit="s").strftime("%d %H:%M"), p["sym"], p["rank"], p["late_h"]) for p in L["shorts"]], "missed", L["missed"], sep="\n  ")
