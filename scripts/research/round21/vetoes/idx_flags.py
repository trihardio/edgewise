"""Loser flags for Jakarta stocks -> data/idx_flags.parquet: kind, code, d0 (date at whose close the flag is known), n (sessions it lasts, counted from d0), d1 (or a fixed last date)."""
import pathlib, sys, warnings
warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; R20 = ME.parents[1] / "round20"; D = ME / "data"; D.mkdir(exist_ok=True)
sys.path.insert(0, str(R20 / "idx_ownership"))


def rows(kind, code, d0, n=0, d1=pd.NaT, w=1.0): return pd.DataFrame(dict(kind=kind, code=list(code), d0=pd.to_datetime(np.asarray(d0)), n=n, d1=d1, w=w))


def build():
    import lk3
    out = []
    x = lk3.table(); x = x[~x.broker & ~x.repo & ~x.pay].copy(); x["net"] = x.vb.fillna(0) - x.vs.fillna(0)
    x["d0"] = x.t.dt.normalize() + pd.to_timedelta(((x.t.dt.hour >= 16)).astype(int), "D")                        # after 16:00 counts for the next session's close
    s = x[x.net < 0]; out += [rows("dirsell", s[s.ins].code, s[s.ins].d0, 60, w=-s[s.ins].net / s[s.ins].val), rows("holdsell", s[~s.ins].code, s[~s.ins].d0, 60, w=-s[~s.ins].net / s[~s.ins].val)]
    b = x[(x.net > 0) & x.ins]; out.append(rows("dirbuy", b.code, b.d0, 60, w=b.net / b.val))
    print("ownership filings", x.t.min(), x.t.max(), "director sales", s.ins.sum(), "other holders", (~s.ins).sum(), s.groupby(s.t.dt.year).size().to_dict())
    r = pd.read_parquet(R20 / "wildcard/data/idx_rm.parquet", columns=["s", "rm", "d"]).sort_values(["s", "d"]); let = r.rm.str[18:]; new = r.s.eq(r.s.shift(1)); board = r.rm.str[4]
    for k in "ELXDMBSCFGQVNK":
        h = let.str.contains(k, regex=False); a = h & new & ~h.shift(1, fill_value=False); q = r[a]; out.append(rows("let" + k, q.s, q.d, 60))
        if k == "E":
            run = (h != h.shift(1, fill_value=False)) | ~new; g = run.cumsum(); z = r[h].assign(g=g[h]).groupby("g").agg(s=("s", "first"), a=("d", "min"), b=("d", "max")); out.append(rows("hasE", z.s, z.a, 0, z.b.values))
    f = board.eq("4") & new & ~board.shift(1).eq("4"); out.append(rows("fca", r[f].s, r[f].d, 60))
    sys.path.insert(0, str(R20 / "idx_links")); from msci_book import events
    e = events(); out.append(rows("msciout", e[e.flow == "SELL"].code, e[e.flow == "SELL"].announce, 0, (e[e.flow == "SELL"].effective - pd.Timedelta(days=1)).values)); out.append(rows("mscijoin", e[e.flow == "BUY"].code, e[e.flow == "BUY"].effective, 60))
    c = pd.read_parquet(R20 / "idx_links/data/local_changes.parquet"); c = c[c["index"].isin(["LQ45", "IDX30"])]; c["day"] = c.ym.dt.start_time - pd.Timedelta(days=1)
    for k, sd in (("join", "add"), ("leave", "drop")): out.append(rows(k, c[c.side == sd].code, c[c.side == sd].day, 60))
    F = pd.concat(out, ignore_index=True).drop_duplicates(["kind", "code", "d0"]); F["code"] = F.code.astype(str).str[-4:]; F.to_parquet(D / "idx_flags.parquet")
    print(F.groupby("kind").agg(n=("code", "size"), stocks=("code", "nunique"), days=("d0", "nunique"), a=("d0", "min"), b=("d0", "max")).to_string())


def mask(days, names, kinds, F=None, n=None, lag=0):
    """T x N bool: flagged at the close of row t. n overrides the window."""
    F = pd.read_parquet(D / "idx_flags.parquet") if F is None else F; days = pd.DatetimeIndex(days); pos = {str(c)[-4:]: i for i, c in enumerate(names)}; m = np.zeros((len(days), len(names)), bool)
    for q in F[F.kind.isin(kinds)].itertuples():
        j = pos.get(q.code)
        if j is None: continue
        a = days.searchsorted(q.d0) + lag; b = days.searchsorted(q.d1, "right") if pd.notna(q.d1) else a + (n or q.n)
        if a < len(days): m[a:b, j] = True
    return m


if __name__ == "__main__": build()
