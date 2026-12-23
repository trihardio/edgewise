"""Fan tokens around their club's matches: loader. Hour h of an event = open of the bar that starts h hours after kick-off (floored to the hour)."""
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).parent / "data"
CL = ["PSG", "BAR", "JUV", "ACM", "ATM", "ASR", "CITY", "LAZIO", "PORTO", "SANTOS"]
def bars():
    o, v = {}, {}
    for s in CL + ["CHZ", "OG", "ALPINE", "BTC"]:
        f = D / "fan" / f"{s}.csv"
        if not f.exists(): continue
        d = pd.read_csv(f, header=None, names=["t", "o", "h", "l", "c", "q", "n"]).drop_duplicates("t")
        d.index = pd.to_datetime(d.t, unit="ms", utc=True); o[s], v[s] = d.o, d.q
    o = pd.DataFrame(o); ix = pd.date_range(o.index[0], o.index[-1], freq="h")
    return o.reindex(ix).ffill(limit=12), pd.DataFrame(v).reindex(ix).fillna(0)
def matches():
    r = []
    for s in CL:
        for f in sorted((D / "espn").glob(f"{s}_*.tsv")):
            if f.stat().st_size == 0: continue
            d = pd.read_csv(f, sep="\t", header=None, names=["id", "ko", "season", "lg", "ha", "gf", "ga", "opp", "st"], quoting=3); d["club"] = s; r.append(d)
    m = pd.concat(r).drop_duplicates(["club", "id"]); m["ko"] = pd.to_datetime(m.ko, utc=True, format="mixed"); m["h0"] = m.ko.dt.floor("h")
    m["res"] = np.where(m.gf > m.ga, "W", np.where(m.gf < m.ga, "L", "D"))
    m["friendly"] = m.season.astype(str).str.contains("Friendl"); m["ucl"] = m.season.astype(str).str.contains("Champions League|Libertadores")
    return m[m.st.isin(["STATUS_FULL_TIME", "STATUS_FINAL_AET", "STATUS_FINAL_PEN"])].sort_values("ko").reset_index(drop=True)
