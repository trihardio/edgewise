"""What separates good sector catch-ups from bad ones: day-clustered mean (bp, after 44bp of costs) by fact tercile, 2020-23 and 2024-26 apart."""
from evsim import *
E_ = pd.read_parquet(D/"cand.parquet"); E_ = E_[~E_.meme & (E_.k == 8) & (E_.p.abs() >= .05)].copy(); E_["s"] = np.sign(E_.p); E_["ap"] = E_.p.abs(); E_["lag"] = E_.x*E_.s/E_.ap; E_ = E_.sort_values("t")
E_ = E_[E_.groupby(["i", "s"]).t.diff().fillna(999) >= 12]; o = np.asarray(O); H = (8, 24, 72, 120)
t, i, s = E_.t.to_numpy(), E_.i.to_numpy(), E_.s.to_numpy(); fc = np.concatenate([np.zeros((N, 1)), np.cumsum(np.nan_to_num(np.asarray(FU)), 1, dtype=np.float64)], 1); last = pd.DataFrame(np.asarray(CL).T).ffill().to_numpy().T; b = np.clip(np.nan_to_num(np.asarray(BB)[i, t//24], nan=1), 0, 2.5)
for h in H:
    u = np.minimum(t+h, T-1); p1 = np.where(np.isfinite(o[i, u]), o[i, u], last[i, u]); E_[f"f{h}"] = s*((p1/o[i, t]-1)-(fc[i, np.minimum(u+1, T)]-fc[i, np.minimum(t+1, T)])-b*(OB[u]/OB[t]-1))-.0044
E_["z"] = E_.ap/(E_.sig*8**.5); E_["mk"] = E_.alt24*E_.s; E_["mkk"] = E_.altk*E_.s; E_["late"] = E_.t >= int(np.flatnonzero(YR == 2024)[0]); E_.to_parquet(D/"ev8.parquet")
def m(q, h): d = q.groupby(q.t//24)[f"f{h}"].mean(); return f"{d.mean()*1e4:5.0f}({d.mean()/d.std()*np.sqrt(len(d)*min(1,24/h)):4.1f},{len(d)})"
for sd in (1, -1):
    q0 = E_[E_.s == sd]; print("UP" if sd > 0 else "DOWN", "all", " ".join(f"{h}h {m(q0[~q0.late], h)} / {m(q0[q0.late], h)}" for h in H))
    for f in ("ap", "z", "lag", "n_moved", "top", "corr", "qr", "mk", "mkk", "sig", "raw"):
        c = q0[f].quantile([1/3, 2/3]).to_numpy()
        for l, k in (("lo", q0[f] <= c[0]), ("mid", (q0[f] > c[0]) & (q0[f] <= c[1])), ("hi", q0[f] > c[1])): q = q0[k]; print(f"{f:8s}{l:4s} <{c[0]:.2f},{c[1]:.2f}  24h {m(q[~q.late], 24)} / {m(q[q.late], 24)}  72h {m(q[~q.late], 72)} / {m(q[q.late], 72)}")
