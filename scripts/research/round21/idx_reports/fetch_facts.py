"""Download instance.zip of reports of stocks that traded, keep every undimensioned fact. One request at a time, short pause; `fetch_facts.py <seconds>`
works that long and stops; run it again to go on. Stops for good on a refusal (403/429). `count` only says how much there is."""
import http.client, io, pathlib, re, sys, time, urllib.parse, zipfile
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"; O = D / "facts"; O.mkdir(exist_ok=True); NP = ME.parents[1] / "round20/idx_improve/data/np"
FACT = re.compile(r'contextRef="(CurrentYearDuration|PriorYearDuration|CurrentYearInstant|PriorEndYearInstant|PriorYearInstant|PriorEndYearDuration)"[^>]*>([^<]{1,120})</[\w-]+:(\w+)>')
UA = {"User-Agent": "paper-research-reader"}


def todo():
    l = pd.read_parquet(D / "list.parquet"); l = l[l.name.str.lower() == "instance.zip"].sort_values("time").drop_duplicates(["code", "year", "per"], keep="last")
    idx = pd.DatetimeIndex(np.load(NP / "idx.npy")); cols = [c[4:] for c in np.load(NP / "cols.npy")]; v = np.load(NP / "v20.npy", mmap_mode="r"); j = {c: i for i, c in enumerate(cols)}
    l = l[l.code.isin(j)]; t = idx.searchsorted(l.rep_time.to_numpy()) - 1
    l["v20"] = [v[a, j[c]] for a, c in zip(t, l.code)]
    # vmax also catches what turns liquid in the next half year, so that its past quarters exist
    l["vmax"] = [np.nanmax(np.r_[0, v[max(0, a - 60):a + 130:10, j[c]]]) for a, c in zip(t, l.code)]
    l = l.sort_values(["code", "rep_time"]); nx = l.groupby("code").v20.shift(-1); l["need"] = (np.fmax(l.v20, nx) >= 1.5e9)    # first what can be traded, and the quarter before it
    return l[l.vmax >= 5e8].reset_index(drop=True)


def parse(b):
    z = zipfile.ZipFile(io.BytesIO(b)); n = [x for x in z.namelist() if x.lower().endswith((".xbrl", ".xml"))][0]
    return [(x[2], x[0], x[1].strip()) for x in FACT.findall(z.read(n).decode("utf-8", "replace")) if x[1].strip()]


def done_set():
    d = set()
    for f in O.glob("*.parquet"): d |= set(map(tuple, pd.read_parquet(f, columns=["code", "year", "per"]).astype({"code": str, "per": str, "year": int}).drop_duplicates().to_numpy()))
    b = D / "bad.csv"
    if b.exists(): d |= {(a, int(y), p) for a, y, p, *_ in (x.split(",") for x in b.read_text().splitlines())}
    return d


if __name__ == "__main__":
    w = todo()
    if sys.argv[1] == "count": print(len(w), w.code.nunique(), "MB", w["size"].sum() / 1e6, w.groupby("year").size().to_dict()); raise SystemExit
    t0 = time.time(); done = done_set()
    w = w[[(a, b, c) not in done for a, b, c in zip(w.code, w.year, w.per)]].assign(big=lambda x: x.vmax >= 1.5e9).sort_values(["need", "big", "year", "per", "code"], ascending=[False, False, True, True, True])
    print("left", len(w), "needed", int(w.need.sum()), "big", int(w.big.sum()), flush=True); out = []; n = bad = 0; con = http.client.HTTPSConnection("www.idx.id", timeout=60)
    for a in w.itertuples():
        if time.time() - t0 > float(sys.argv[1]): break
        time.sleep(.4)
        try:
            for k in (0, 1):                        # one kept-alive connection; reopen once when the server closed it
                try:
                    con.request("GET", urllib.parse.quote(a.path), headers=UA); r = con.getresponse(); b = r.read(); break
                except (http.client.HTTPException, OSError):
                    if k: raise
                    con.close()
            if r.status in (403, 429): print("refused", r.status, flush=True); bad = 1; break
            assert r.status == 200, r.status
            f = parse(b); assert f, "empty"; out.append(pd.DataFrame(f, columns=["tag", "ctx", "val"]).assign(code=a.code, year=a.year, per=a.per)); n += 1
        except Exception as e:
            open(D / "bad.csv", "a").write(f"{a.code},{a.year},{a.per},{type(e).__name__} {str(e).replace(',', ';')}\n"); con.close()
    if out:
        x = pd.concat(out).astype({"code": "category", "per": "category", "tag": "category", "ctx": "category", "year": "int16"}); p = O / f"{int(t0)}.parquet"
        x.to_parquet(p.with_suffix(".tmp")); p.with_suffix(".tmp").rename(p)
    print("got", n, "in", round(time.time() - t0), "left", len(w) - n, flush=True)
    raise SystemExit(1 if bad or not len(w) else 0)
