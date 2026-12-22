"""How much of the sealed number is the starting day? F2 and HI-only started in each month from 2021-04 to 2025-04, all read over 2025-05 to 2026-12-11. Diagnostic."""
from book import *
END = pd.Timestamp("2026-12-12"); m = load(END); f = facts(m, END); R = []
S = {n: score(m, f, k, "all").where(f["sue"].notna() & f["ep"].notna()) for n, k in (("F2", ["sue", "ep", "dist52"]), ("HI", ["dist52"]))}
for st in pd.date_range("2021-04-01", "2025-01-01", freq="3MS"):
    r = dict(start=str(st.date()))
    for n, s in S.items():
        e, _ = run(m, s, start=st); w = e[e.index >= "2025-01-20"]; w = w / w.iloc[0]; a = stats(w); r |= {n + "_cagr": a["cagr"], n + "_sh": a["sharpe"], n + "_dd": a["dd"], n + "_2026": 100 * (w.iloc[-1] / w[w.index < "2026-01-01"].iloc[-1] - 1)}
    R.append(r)
T = pd.DataFrame(R).round(2); T.to_csv("out/d3_path_long.csv", index=False); print(T.describe().loc[["min", "50%", "max"]].round(2).to_string()); print("F2 above HI in", int((T.F2_cagr > T.HI_cagr).sum()), "of", len(T), "| F2 2026 above 0 in", int((T.F2_2026 > 0).sum()))
