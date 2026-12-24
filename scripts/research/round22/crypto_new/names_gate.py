"""Every Gate perp that ever traded since 2020, dead ones in (Tardis.dev's public symbol list), and which of them our Binance panel lacks."""
import json, urllib.request
from base import *
u = lambda q: json.load(urllib.request.urlopen(urllib.request.Request(q, headers={"User-Agent": "paper-research-reader"}), timeout=60))
s = pd.DataFrame(u("https://api.tardis.dev/v1/exchanges/gate-io-futures")["availableSymbols"]); print(s.columns.tolist(), s.type.value_counts().to_dict())
s["id"] = s.id.str.upper(); s = s[s.id.str.endswith("_USDT")]; s["since"] = pd.to_datetime(s.availableSince, utc=True).dt.tz_localize(None); s["to"] = pd.to_datetime(s.availableTo, utc=True).dt.tz_localize(None) if "availableTo" in s else pd.NaT
g = pd.DataFrame(u("https://api.gateio.ws/api/v4/futures/usdt/contracts"))[["name", "contract_type", "quanto_multiplier", "create_time", "taker_fee_rate"]]; s = s.merge(g, left_on="id", right_on="name", how="outer"); s["id"] = s.id.fillna(s.name)
s["coin"] = s.id.str[:-5]; P = Pan("2023-08-01"); have = set(P.coin); have |= {"1000" + c for c in have}; s["in_panel"] = s.coin.isin(have); s["file"] = s.coin.map(lambda c: (D / "gate_all" / f"{c}.parquet").exists())
print(len(s), "ever; live crypto", (s.contract_type == "").sum(), "dead", s.name.isna().sum()); print(s.groupby([s.contract_type.fillna("dead"), "in_panel", "file"]).size()); s.drop(columns=["name"]).to_parquet(D / "gate_names.parquet")
