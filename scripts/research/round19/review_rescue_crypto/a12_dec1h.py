"""December again with real hourly opens for every coin the account held, so the stop sees hourly prices as the rule says."""
import json, urllib.request, time
from eng import *
D = load("data/raw_dec.npz"); O = D["O"]; cut = 60600; rsi, E = indicators(D["C4"]); S = signals(D["C4"], rsi, E[200], ranks(D["QV"], skip=D["b"])); done = set(); end = int(D["last"][D["b"]])
for _ in range(4):                                            # a changed stop can free a slot for a new coin, so repeat until nothing is missing
    r, t, g = run(D, S, detail=True); need = {D["syms"][D["b"]], *t[t.h1 >= cut].sym} - done
    if not need: break
    for s in need:
        u = f"https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=1h&startTime={int((T0 + pd.Timedelta(hours=cut)).timestamp() * 1000)}&limit=600"
        for k in json.loads(urllib.request.urlopen(u, timeout=20).read()):
            h = int(k[0] / 3.6e6 - T0.value / 3.6e12)
            if h <= end: O[h, D["syms"].index(s)] = float(k[1])
        done.add(s); time.sleep(.1)
F = D["F"]; print("hourly coins", len(done), "still missing", len(need), "| held coins with no December funding", [s for s in done if not F[cut:, D["syms"].index(s)].any()])
for nm, bf in (("free", False), ("btc funding", True)):
    r, t, g = run(D, S, detail=True, btc_fund=bf); r.to_pickle(H / f"data/dec_{nm}.pkl"); print(nm, "December %.2f%%" % (100 * ((1 + r["2026-12"]).prod() - 1)), stat(r), t[t.h1 >= cut].why.value_counts().to_dict())
