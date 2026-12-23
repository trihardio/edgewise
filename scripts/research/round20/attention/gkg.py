"""GDELT Global Knowledge Graph (public ClickHouse copy, live within the hour) -> per name and attention day D (articles seen D-1 20:00 .. D 19:59 UTC):
n articles, nf articles with a stock market theme, sources, mean tone. Names: every title that leads to the Wikipedia article, spelled GDELT's way."""
import sys; sys.dont_write_bytecode = True
import re, time
from pathlib import Path
import pandas as pd
from ch import q, esc
ME = Path(__file__).parent; D = ME / "data/gkg"; D.mkdir(exist_ok=True)
SUF = r" (inc|incorporated|corp|corporation|co|company|companies|ltd|limited|plc|holdings|holding|group|llc|lp|sa|nv|ag|tbk|pt|persero)$"
def norm(s):
    s = re.sub(r"\(.*?\)|/.*", "", s.replace("_", " ").lower()); s = re.sub(r"['\u2019]s\b", "", s); s = re.sub(r"[^a-z0-9]+", " ", s).strip(); s = re.sub(r"^pt ", "", s)
    for _ in range(3): s = re.sub(SUF, "", s)
    return s
def names():
    r = pd.read_csv(ME / "data/red_us.csv", keep_default_na=False).merge(pd.read_csv(ME / "data/map_us.csv")[["j", "title"]], on="title"); r["id"] = "us:" + r.j.astype(str)
    x = [r[["id", "path"]]]
    i = pd.read_csv(ME / "data/wd_idx.csv", keep_default_na=False); i = i[i.t != ""]; x += [pd.DataFrame(dict(id="idx:" + i.t, path=i[c])) for c in ("en", "id")]
    a = pd.concat(x); a["nm"] = a.path.map(norm); a = a[(a.nm.str.len() >= 4) | a.nm.isin(["ibm", "amd", "ups", "nio", "ea", "hp", "dell", "nike", "visa"])].drop_duplicates(["id", "nm"]); a = a[a.groupby("nm").id.transform("nunique") == 1]
    c = pd.read_csv(ME / "data/us/cols.csv"); ok = {f"us:{int(c.j[k])}" for k in live()}; a = a[a.id.str.startswith("idx") | a.id.isin(ok)]; t = pd.read_csv(ME / "data/map_us.csv"); own = dict(zip("us:" + t.j.astype(str), t.title.map(norm)))
    a["o"] = (a.nm != a.id.map(own)).astype(int); a["L"] = a.nm.str.len(); a = a.sort_values(["id", "o", "L"]).groupby("id").head(6).drop(columns=["o", "L"])                # the query has a size limit: the article's own name and the five shortest others
    a["g"] = pd.factorize(a.id)[0]; return a
def live():
    """issuers ever in the tradable US list"""
    from us_lib import universe; return [int(k) for k in universe().any(0).nonzero()[0]]
if __name__ == "__main__":
    a = names(); key = a.drop_duplicates("g")[["g", "id"]]; print("names", len(a), "ids", len(key), a.id.str[:3].value_counts().to_dict(), flush=True); a.to_csv(ME / "data/gkg_names.csv", index=False)
    v = ",".join(f"({g},'{esc(n)}')" for g, n in zip(a.g, a.nm)); x = "replaceRegexpOne(%s,'" + SUF + "','')"; o = x % (x % "arrayJoin(splitByChar(';',v1_organizations))")
    for m in pd.period_range(sys.argv[1], sys.argv[2], freq="M")[::-1]:
        f = D / f"{m}.parquet"
        if f.exists(): continue
        t0 = time.time(); s = f"{m.start_time - pd.Timedelta(hours=4):%Y-%m-%d %H:%M:%S}"; e = f"{(m + 1).start_time - pd.Timedelta(hours=4):%Y-%m-%d %H:%M:%S}"
        d = q(f"""with nm as (select * from values('g UInt32, nm String', {v}))
 select nm.g g, x.d d, toUInt32(uniqExact(x.id)) n, toUInt32(uniqExactIf(x.id, x.fin)) nf, toUInt32(uniqExact(x.src)) src, toFloat32(avg(x.tone)) tone, toFloat32(avgIf(x.tone, x.fin)) tonef from
 (select toDate(date + interval 4 hour) d, gkg_record_id id, source_common_name src, position(v1_themes,'ECON_STOCKMARKET')>0 fin, toFloat32OrZero(splitByChar(',',v15_tone)[1]) tone, {o} nm
  from datasets.gdelt_gkg where date>='{s}' and date<'{e}' and v1_organizations!='') x join nm on nm.nm=x.nm group by g, d""")
        d = d.merge(key, on="g").drop(columns="g"); d.to_parquet(f); print(m, len(d), d.id.nunique(), round(time.time() - t0), "s", flush=True)
