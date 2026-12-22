from idx_lib import *
Z = load(); I = ind(Z); day = pd.DatetimeIndex(Z["day"]); V = dict(t10=(10, 0, None), t20=(20, 0, None), t60tr3=(60, 3, None), t126ma100tr4=(126, 4, "m100")); out = []
rng = np.random.default_rng(0); S = list(zip(Z["rules"], Z["S"]))
S.append(("RANDOM", Z["base"] & (rng.random(Z["base"].shape) < .012)))
for r, M in S:
    M = M & Z["base"]
    for v, (T, tr, ma) in V.items():
        for j in np.where(M.any(0))[0]:
            busy = -1
            for t in np.where(M[:, j])[0]:
                if t <= busy: continue
                q = trade(Z, I, t, j, T, tr, ma)
                if q: out.append((r, v, t, j, *q)); busy = q[1]
d = pd.DataFrame(out, columns="rule exit s j e x net r".split()); d["day"] = day[d.s]; d["y"] = d.day.dt.year; d.to_parquet(HERE / "data/idx_ev.parquet")
d["era"] = pd.cut(d.y, [1999, 2009, 2014, 2019, 2022, 2024, 2026], labels=["-09", "10-14", "15-19", "20-22", "23-24", "25-26"])
for v in V: print(v); print((d[d.exit == v].pivot_table(index="rule", columns="era", values="net", aggfunc="mean", margins=True) * 100).round(1).to_string()[:1900])
