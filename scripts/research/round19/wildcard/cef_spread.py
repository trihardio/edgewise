"""Second opinion on trading cost: Roll and one-tick measures from 1-minute bars of the last 7 days."""
import json, time, urllib.request; from cef_book import *
rng = np.random.default_rng(0); L = sorted(rng.choice(ok.columns[ok.iloc[-1]], 60, replace=False)); o = []
for s in L:
    r_ = json.load(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=7d&interval=1m", headers={"User-Agent": "Mozilla/5.0"}), timeout=40))["chart"]["result"][0]; c = pd.Series(r_["indicators"]["quote"][0]["close"], pd.to_datetime(r_["timestamp"], unit="s")).dropna(); d = np.log(c).diff().where(c.index.to_series().dt.date.diff().eq(pd.Timedelta(0)) if False else c.index.normalize() == pd.Index(c.index.normalize()).to_series().shift(1).to_numpy()).dropna()
    cv = np.mean(d.to_numpy()[1:] * d.to_numpy()[:-1]); o.append((s, len(c), 100 * 2 * max(-cv, 0) ** .5, 1 / c.iloc[-1], 100 * SP[-1][C.columns.get_loc(s)], usd[s].iloc[-1] / 1e6)); time.sleep(.3)
d = pd.DataFrame(o, columns="s bars roll_pct cent_pct used_pct musd".split()); print(d.describe().loc[["25%", "50%", "75%"]].round(3).to_string()); print("spread by dollar volume:", d.groupby(pd.cut(d.musd, [0, 1, 2, 5, 100]))[["roll_pct", "cent_pct", "used_pct"]].median().round(3).to_dict("index"))
