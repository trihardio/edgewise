"""Release texts -> statement rows data/pr_rows.parquet (shape of round 20's wide table, accession PR...), and a check of every item against the report that came later.
Sources: data/ex (2026, plain text) and data/tok (a random eighth of 2014 to 2025, as tokens). `rows.py show <item>` prints misses."""
import glob, json
from early import *
import parse, pyarrow.parquet as pq
IT = [k for v in parse.ITEMS.values() for k, _ in v if k not in ("net_income2", "revenue2", "tle")]
def decoder():
    d = json.load(open(DD / "tokenizer.json", encoding="utf-8")); v = d["model"]["vocab"]; v = v if isinstance(v, dict) else {t[0]: i for i, t in enumerate(v)}; n = max(max(v.values()), max((x["id"] for x in d["added_tokens"]), default=0)) + 1; o = [b""] * n; sp = {x["id"]: x for x in d["added_tokens"]}
    bs = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256)); cs = bs[:]; k = 0
    for b in range(256):
        if b not in bs: bs.append(b); cs.append(256 + k); k += 1
    u = {chr(c): b for b, c in zip(bs, cs)}
    for t, i in v.items():
        if i not in sp: o[i] = bytes(u[c] for c in t) if all(c in u for c in t) else t.encode()
    for i, x in sp.items(): o[i] = b"" if x["content"].startswith("<|") else x["content"].encode()
    return lambda x: b"".join(o[i] for i in x).decode("utf-8", "replace")
def texts():
    """(accession without dashes, text of all EX-99 parts in order)"""
    for f in sorted(glob.glob(str(DD / "ex/*.parquet"))):
        t = pq.read_table(f, columns=["accession_no", "exhibit_type", "exhibit_number", "text"]).to_pandas(); t = t[t.exhibit_type.str.startswith("EX-99")].sort_values(["accession_no", "exhibit_type"])
        for an, g in t.groupby("accession_no"): yield an.replace("-", ""), "\n\n".join(x[:250000] for x in g.text), "ex"
    fs = sorted(glob.glob(str(DD / "tok/*.parquet"))); dec = decoder() if fs else None
    for f in fs:
        p = pq.ParquetFile(f); buf = {}
        for g in range(p.metadata.num_row_groups):
            t = p.read_row_group(g).to_pylist()
            for r in t: buf.setdefault(r["accession"].replace("-", ""), []).append((r["sequence"], r["tokens"][:60000]))
        for an, v in buf.items(): yield an, "\n\n".join(dec(x) for _, x in sorted(v, key=lambda q: q[0])), "tok"
def events():
    e = np.load(DD / "ev_po.npz"); r = pd.read_parquet(DD / "releases.parquet").set_index("r"); i = np.flatnonzero(e["row"] >= 0); x = np.load(UF / "data/evt2.npz"); late = x["X"][:, list(x["names"]).index("f_late")]
    d = pd.DataFrame({"i": i, "j": e["j"][i], "a0": e["a0"][i], "mc": e["mc"][i], "an": r.an.reindex(e["row"][i]).str.replace("-", "").values, "et": r.et.reindex(e["row"][i]).values}); d["pe"] = days[d.a0] - late[i].astype(int); return d.drop_duplicates("an")
def prior(ev):
    """total assets and revenue of the newest report accepted before the release"""
    c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2; set TimeZone='America/New_York'"); c.register("e", pd.DataFrame({"an": ev.index, "cik": [str(ciks[j]) for j in ev.j], "et": pd.to_datetime(ev.et.values)}))
    o = {}
    for k, w in (("total_assets", "true"), ("revenue", "quarters=1")):
        x = c.execute(f"select e.an, arg_max({k},(w.period_end,w.accepted_at)) v from read_parquet('{UF}/data/wide/*.parquet') w join e using(cik) where {k}>0 and {w} and w.accepted_at::timestamp<e.et and w.accepted_at::timestamp>e.et-interval 400 day group by 1").df()
        for a, v in zip(x.an, x.v): o.setdefault(a, {})[k] = v
    return o
def main():
    ev = events().set_index("an"); out = []; seen = no = fixed = 0; last = prior(ev)
    for an, t, src in texts():
        if an not in ev.index: continue
        v = ev.loc[an]; seen += 1; pe = pd.Timestamp(v.pe).date()
        try: r = parse.parse_doc(t, pe)
        except RecursionError: r = {}
        no += not r; k = [np.log10(abs(y[c] / last[an][c])) for y in r.values() for c in ("total_assets", "revenue") if an in last and y.get(c) and last[an].get(c)]          # thousands read as dollars or the other way: the last report on file tells
        s = 1e-3 if k and k[0] > 2.3 else 1e3 if k and k[0] < -2.3 else 1.; fixed += s != 1; r = {q: {c: v_ * (1 if c == "eps_diluted" else s) for c, v_ in y.items()} for q, y in r.items()}
        for q, y in r.items(): out.append(dict(cik=str(ciks[v.j]), accession_number="PR" + an, period_end=pe, quarters=q, form="10-Q", accepted_at=pd.Timestamp(v.et), src=src, i=v.i, mc=v.mc, **y))
    d = pd.DataFrame(out).reindex(columns=["cik", "accession_number", "period_end", "quarters", "form", "accepted_at", "src", "i", "mc"] + IT); d.to_parquet(DD / "pr_rows.parquet"); print("releases read", seen, "nothing found", no, "scale corrected", fixed, "rows", len(d), d.groupby("src").accession_number.nunique().to_dict()); check(d)
def check(d, show=None):
    c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2"); c.register("d", d[["cik", "period_end", "quarters"]].drop_duplicates()); cl = ",".join(f"arg_min({k},(w.accepted_at)) {k}" for k in IT)
    w = c.execute(f"select cik,period_end,quarters,{cl} from read_parquet('{UF}/data/wide/*.parquet') w join d using(cik,period_end,quarters) where form in('10-K','10-Q') and currency='USD' group by all").df()
    for x in (w, d): x["period_end"] = pd.to_datetime(x.period_end).astype("datetime64[s]")
    m = d.merge(w, on=["cik", "period_end", "quarters"], suffixes=("", "_w")); m["small"] = m.mc < 3e8
    for src, g0 in m.groupby("src"):
        g = g0[g0.small]; o = []
        for k in IT:
            a, b = g[k].astype(float), g[k + "_w"].astype(float); h = b.notna() & (b != 0); f = h & a.notna(); ok = (a - b).abs() <= .011 * b.abs() + (.0051 if k == "eps_diluted" else 0); o.append(f"{k} {h.sum()} found {f.sum() / max(h.sum(), 1):.2f} right {ok[f].mean():.2f}")
        print(src, len(g), "| " + "\n  ".join(" | ".join(o[z:z + 3]) for z in range(0, len(o), 3)))
    if show: a, b = m[show].astype(float), m[show + "_w"].astype(float); x = m[m.small & a.notna() & b.notna() & ((a - b).abs() > .011 * b.abs())]; print(x[["accession_number", "quarters", show, show + "_w"]].sample(min(12, len(x)), random_state=1).to_string())
if __name__ == "__main__":
    if len(sys.argv) > 2: check(pd.read_parquet(DD / "pr_rows.parquet"), sys.argv[2])
    else: main()
