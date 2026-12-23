"""Korea, a market no earlier round used: listed companies (live and delisted, asia_stocks lab's KRX list) with a Korean Wikipedia article, daily bars from Naver -> data/kr/<code>.parquet, data/map_kr.csv.
kr_fetch.py map | px"""
import sys; sys.dont_write_bytecode = True
import json, re
from pathlib import Path
import pandas as pd
import net
ME = Path(__file__).parent; D = ME / "data/kr"; D.mkdir(exist_ok=True)
if sys.argv[1] == "map":
    k = pd.read_parquet(ME.parent / "asia_stocks/data/kr_list.parquet").drop_duplicates("code", keep="last"); w = pd.read_csv(ME / "data/wd_kr.csv", dtype=str, keep_default_na=False); base = lambda s: re.sub(r"\s*\(.*?\)|주식회사|\(주\)|\s", "", s).lower()
    w["code"] = w.t.str.extract(r"(\d{6})")[0]; by = k.assign(b=k.name.map(base)).drop_duplicates("b", keep=False).set_index("b").code; w["code"] = w.code.fillna(w.title.map(base).map(by)); m = w.dropna(subset=["code"]).drop_duplicates("code"); m = m[m.code.isin(k.code)]
    m = m[["code", "title"]].merge(k[["code", "name", "dead"]], on="code"); m.columns = ["id", "title", "name", "dead"]; m.to_csv(ME / "data/map_kr.csv", index=False); print("articles", w.title.nunique(), "matched codes", len(m), "dead", int((m.dead.fillna("") != "").sum())); print(m.head(5).to_string()); print("unmatched", w[w.code.isna()].title.drop_duplicates().head(40).tolist())
else:
    m = pd.read_csv(ME / "data/map_kr.csv", dtype=str); n = 0
    for c in m.id:
        f = D / f"{c}.parquet"
        if f.exists(): continue
        r = net.get(f"https://api.finance.naver.com/siseJson.naver?symbol={c}&requestType=1&startTime=20150101&endTime=20261222&timeframe=day", pause=.6)
        rows = [json.loads(x)[:6] for x in re.findall(r'\["\d{8}"[^\]]*\]', (r or b"").decode("utf8", "replace"))]; x = pd.DataFrame(rows, columns=["d", "o", "h", "l", "c", "v"]); x["d"] = pd.to_datetime(x.d); x[["o", "h", "l", "c", "v"]] = x[["o", "h", "l", "c", "v"]].astype("f4"); t = f.with_suffix(".tmp"); x.to_parquet(t); t.rename(f); n += 1
        if n % 50 == 0: print(n, c, len(x), flush=True)
    print("done", n)
