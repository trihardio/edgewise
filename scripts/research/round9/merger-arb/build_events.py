"""Step 2f: build events.csv from (1) the www.idx.id disclosures (2023-07 onward: the endpoint holds nothing earlier) and (2) the hand-curated
events_manual.csv (news articles, 2015 to mid-2023). A field the sources do not state stays blank.
usage: python build_events.py --att-cache <dir>     (needs fetch_announcements.py, parse_pdfs.py and fetch_attachments.py to have run)
"""
from __future__ import annotations
import argparse, csv, re, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import terms as T
from fetch_names import norm as _norm

OUT = Path(__file__).resolve().parents[4] / "data/results/research/round9/merger-arb"
STMT = re.compile(r"(keterbukaan informasi|pengumuman|pernyataan|pelaksanaan)[^|]*(penawaran tender|mandatory tender|\bMTO\b|tender wajib|tender sukarela|tender offer)", re.I)
NOT_STMT = re.compile(r"bukti iklan|hasil|laporan|perubahan tanggal|perpanjangan|koreksi|surat utang|obligasi|sukuk|consent|senior notes|perubahan dan/atau|tambahan informasi|informasi tambahan|perbaikan", re.I)
RESULT = re.compile(r"hasil|laporan (pelaksanaan|hasil)|penyelesaian|pelaksanaan (penawaran|mandatory)|berakhirnya", re.I)
CANCEL = re.compile(r"pembatalan|dibatalkan|batal", re.I)
TAKEOVER = re.compile(r"pengambilalihan|pengendali baru|negosiasi|perubahan pengendali|go private|tertutup", re.I)
SUSPEND = re.compile(r"penghentian sementara|suspensi|suspend", re.I)

def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--att-cache", required=True); a = ap.parse_args()
    global NAMES
    NAMES = pd.read_csv(OUT / "idx_stock_names.csv")
    names = NAMES
    cache = Path(a.att_cache)
    ann = pd.read_csv(OUT / "announcements_raw.csv"); ann["date"] = pd.to_datetime(ann["date"])
    cov = pd.read_csv(OUT / "idx_cover_parsed.csv"); cov["date"] = pd.to_datetime(cov["date"])
    att = pd.read_csv(OUT / "attachments_index.csv"); att["date"] = pd.to_datetime(att["date"])
    def att_text(code, day, title=None):
        s = att[(att.code == code) & (att.date == day)]
        if title is not None: s = s[s.title == title]
        return "\n".join((cache / f"{k}.txt").read_text(encoding="utf-8") for k in s.key if (cache / f"{k}.txt").exists())

    # ---- statement rows: title looks like the offer statement, not an advert / result / correction
    st = ann[(ann.date >= "2023-07-01") & ann.title.map(lambda t: bool(STMT.search(t)) and not NOT_STMT.search(t))].copy()
    rows = []
    for r in st.itertuples():
        c = cov[(cov.code == r.code) & (cov.date == r.date) & (cov.title == r.title)]
        d = {"price": None, "period_start": None, "period_end": None, "payment_date": None, "acquirer": ""}
        if len(c) and not pd.isna(c.iloc[0].price): d.update(price=float(c.iloc[0].price))
        if len(c) and isinstance(c.iloc[0].period_start, str): d.update(period_start=c.iloc[0].period_start, period_end=c.iloc[0].period_end)
        if len(c) and isinstance(c.iloc[0].acquirer, str): d["acquirer"] = c.iloc[0].acquirer
        x = T.extract(att_text(r.code, r.date, r.title))
        for k in ("price", "period_start", "period_end", "payment_date"):
            if d[k] is None: d[k] = x[k]
        rows.append({"code": r.code, "date": r.date, "title": r.title, "pdf": r.pdf, **d})
    st = pd.DataFrame(rows)
    # read from the titles: BBNI = tender for its own AT1 capital securities, LPKR = bond tender / bidder-side filing for SILO. Not tender offers for their own shares.
    st = st[~st.code.isin(["BBNI", "LPKR"])]
    # ---- one event per (code, period start); rows without a period join the nearest event of the same code within 45 days
    ev = []
    for code, g in st.groupby("code"):
        g = g.sort_values("date"); have = g[g.period_start.notna()]
        keys = sorted(set(have.period_start))
        groups = {k: have[have.period_start == k] for k in keys}
        for _, r in g[g.period_start.isna()].iterrows():
            near = [k for k in keys if abs((pd.Timestamp(k) - r.date).days) <= 45]
            if near: groups[near[0]] = pd.concat([groups[near[0]], r.to_frame().T])
            else: groups.setdefault(f"nokey-{r.date.date()}", pd.DataFrame([r]))
        for k, h in groups.items():
            ev.append((code, k, h.sort_values("date")))
    out = []
    for code, k, h in ev:
        first = h.iloc[0]; ps = None if str(k).startswith("nokey") else str(k)
        pe = next((x for x in h.period_end if isinstance(x, str)), None)
        price = next((float(x) for x in h.price if x is not None and not pd.isna(x)), None)
        pay = next((x for x in h.payment_date if isinstance(x, str)), None)
        titles = " | ".join(h.title.str[:60].unique())
        typ = "voluntary" if re.search(r"sukarela|VTO|voluntary", titles, re.I) else "MTO"
        # confirmed statement date = the cover date, only if it sits right around the tender start (the statement runs 1 day ahead of the period)
        stmt = None
        if ps:
            early = [d for d in h["date"] if (pd.Timestamp(ps) - d).days >= -3]      # later rows are corrections or adverts, not the statement
            if early: stmt = min(early).date()
        post = ann[(ann.code == code) & (ann.date >= (pd.Timestamp(pe) if pe else first.date))]
        res = post[post.title.map(lambda t: bool(RESULT.search(t)) and bool(re.search(r"tender|mandatory|MTO", t, re.I)) and not re.search(r"surat utang|obligasi|sukuk|notes", t, re.I)).astype(bool)]
        res = res[res["date"] <= (pd.Timestamp(pe) if pe else first["date"]) + pd.Timedelta(days=75)]
        canc = post[post["title"].map(lambda t: bool(CANCEL.search(t)) and bool(re.search(r"tender", t, re.I))).astype(bool)]
        canc = canc[canc["date"] <= (pd.Timestamp(pe) if pe else first["date"]) + pd.Timedelta(days=75)]
        outcome = "cancelled" if len(canc) else ("completed" if len(res) else "")
        if pay and pe and not (1 <= (pd.Timestamp(pay) - pd.Timestamp(pe)).days <= 30): pay = None   # a misread date: dropped, never repaired
        if len(res) and pay is None:                                   # payment date from the result report text
            for rr in res.itertuples():
                x = T.extract(att_text(code, rr.date, rr.title) + "\n" + "")
                if x["payment_date"] and pe and 1 <= (pd.Timestamp(x["payment_date"]) - pd.Timestamp(pe)).days <= 30: pay = x["payment_date"]; break
        pre = ann[(ann.code == code) & (ann.date < first.date) & (ann.date >= first.date - pd.Timedelta(days=240)) & ann.title.map(lambda t: bool(TAKEOVER.search(t)) and not NOT_STMT.search(t.split(" - ")[0])).astype(bool)]
        susp = ann[(ann.code == code) & (ann.date >= first.date - pd.Timedelta(days=30)) & (ann.date <= (pd.Timestamp(pe) if pe else first.date) + pd.Timedelta(days=30)) & ann.title.map(lambda t: bool(SUSPEND.search(t))).astype(bool)]
        names = pd.read_csv(OUT / "idx_stock_names.csv") if "NAMES" not in globals() else NAMES
        txt = " ".join(att_text(code, d_, t_) for d_, t_ in zip(h["date"], h["title"]))
        tname = ""
        m_ = re.search(r"(?:Perusahaan Sasaran|Perusahaan Terbuka|atas saham[- ]saham|atas saham|saham[- ]saham)[^.]{0,30}?(PT\.? [A-Z][A-Za-z0-9&\.\- ]{3,50}? Tbk)", re.sub(r"\s+", " ", txt))
        if m_: tname = m_.group(1)
        tcode = ""
        if tname:
            hit = names[names.norm == _norm(tname)]
            if len(hit): tcode = hit.iloc[0].code
        filer_name = ""
        fm = re.search(r"Nama Perusahaan\s+(.+?)\s+Kode Emiten", re.sub(r"[ \t]+", " ", txt), re.S) if False else None
        note_t = ""
        if tcode and tcode != code: note_t = f"filed under {code}; target resolved from text: {tname}"
        out.append({"ticker": tcode or code, "target": tname, "filer_code": code, "acquirer": next((x for x in h.acquirer if isinstance(x, str) and x), ""), "type": typ,
                    "first_disclosed": pre.date.min().date() if len(pre) else "", "stmt_date": stmt or "", "stmt_date_derived": "",
                    "offer_price": price if price is not None else "", "period_start": ps or "", "period_end": pe or "", "payment_date": pay or "",
                    "outcome": outcome, "cancel_date": canc.date.min().date() if len(canc) else "",
                    "sources": "|".join(sorted(set(h.pdf))), "confidence": "idx.id disclosure", "era": "idx",
                    "notes": f"{note_t + '; ' if note_t else ''}titles: {titles[:160]}; suspension notices near the offer: {len(susp)}; result reports after the offer: {len(res)}"})
    idx = pd.DataFrame(out)
    # same offer filed by two codes (bidder and target): keep the filer that is NOT the bidder; the bidder's own filing names itself in the acquirer field
    idx["_k"] = idx.offer_price.astype(str) + "|" + idx.period_start.astype(str)
    drop = []
    for k, g in idx[idx.offer_price != ""].groupby("_k"):
        if g.ticker.nunique() > 1:
            for i_, r_ in g.iterrows():
                nm = names[names.code == r_.ticker].norm.tolist() if "names" in dir() else []
                if nm and nm[0] and nm[0] in _norm(" ".join(g.acquirer.astype(str))): drop.append(i_)
    idx = idx.drop(index=drop).drop(columns="_k")
    # after target resolution two filings of one offer can share (ticker, price, period): keep the one with more fields
    idx["_n"] = idx.apply(lambda r: sum(str(r[c]) not in ("", "nan") for c in ("stmt_date", "payment_date", "outcome", "first_disclosed", "acquirer")), axis=1)
    idx = idx.sort_values("_n", ascending=False).drop_duplicates(["ticker", "offer_price", "period_start"], keep="first").drop(columns="_n")
    # empty fragments (no price, no period) of a ticker that already has a full row are the same offer's side notices
    full = set(idx[idx.period_end != ""].ticker)
    frag = idx[(idx.offer_price == "") & (idx.period_end == "") & idx.ticker.isin(full)].index
    idx = idx.drop(index=frag)
    # EDGE: Digital Edge tender to take the company private and delist it (go-private, POJK 3/2021), not a change-of-control MTO
    idx.loc[idx.ticker == "EDGE", "type"] = "delisting"
    print("dropped as bidder-side duplicate filings:", len(drop), "| empty fragments:", len(frag))
    # ---- manual (news) events
    man = pd.read_csv(Path(__file__).resolve().parent / "events_manual.csv", dtype=str).fillna("")
    man["era"] = "news"; man["cancel_date"] = ""; man["filer_code"] = man["ticker"]
    allv = pd.concat([man, idx], ignore_index=True)
    cols = ["ticker", "target", "filer_code", "acquirer", "type", "first_disclosed", "stmt_date", "stmt_date_derived", "offer_price", "period_start", "period_end", "payment_date", "outcome", "cancel_date", "sources", "confidence", "era", "notes"]
    # no confirmed statement date and no derived one: use the day before the period starts (the period opens 1 day after the announcement), flagged by the derived column
    need = (allv.stmt_date.fillna("") == "") & (allv.stmt_date_derived.fillna("") == "") & (allv.period_start.fillna("") != "")
    allv.loc[need, "stmt_date_derived"] = (pd.to_datetime(allv.loc[need, "period_start"]) - pd.Timedelta(days=1)).dt.date.astype(str)
    allv = allv[cols].sort_values(["stmt_date", "stmt_date_derived", "period_start", "ticker"], key=lambda s: s.astype(str)).reset_index(drop=True)
    allv.to_csv(OUT / "events.csv", index=False)
    print("events", len(allv), "| idx era", len(idx), "| news era", len(man))

if __name__ == "__main__":
    main()
