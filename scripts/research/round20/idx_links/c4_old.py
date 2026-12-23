"""Parse the 2007-2014 lists with round 13's parser and matcher; print every match for reading by eye."""
import sys, pathlib, csv, json
ME = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ME.parents[1] / "idx_round13/w3_events")); sys.dont_write_bytecode = True
import msci_events as m
OLD = ME / "data/msci_old"; nm = m.names(); ct = {c: m.toks(n) for c, n in nm.items()}; rev = {}; bad = []
for f in sorted(OLD.glob("*.pdf")):
    t, k = f.stem.split("_")
    try: rev.setdefault(t, {})[k] = m.parse(f)
    except Exception as e: bad.append((f.name, repr(e)[:50]))
print("parsed", {t: {k: (str(v[0]), str(v[1]), len(v[2]), len(v[3])) for k, v in r.items()} for t, r in rev.items()}); print("bad", bad)
GLUE = {"BANK INT'L INDONESIABANK PAN INDONESIA": ("BNII", "PNBN"), "BAYAN RESOURCES GROUPBANK BUKOPIN": ("BYAN", "BBKP"), "ENERGI MEGA PERSADABENTOEL INTL INVESTAM": ("ENRG", "RMBA"), "INDAH KIAT PULP & PAPERCITRA MARGA NUSAP": ("INKP", "CMNP"),
  "JASA MARGA (PERSERO)BHAKTI INVESTAMA": ("JSMR", "BHIT"), "LIPPO KARAWACI TBKINDAH KIAT PULP & PAPE": ("LPKR", "INKP"), "MITRA RAJASA PTDARMA HENWA": ("MIRA", "DEWA"), "PANIN LIFE TBK PTLIPPO KARAWACI TBK": ("PNLF", "LPKR"), "TB BATUBARA BUKIT ASAMENERGI MEGA PERSAD": ("PTBA", "ENRG"), "TRUBA ALAM MANUNGGAL ENGBANK INT'L INDON": ("TRUB", "BNII")}   # the old layout is narrower, so two names run together: (added, deleted)
def unglue(a, d):
    A_, D_ = [], []
    for x in a:
        if x.startswith("None") and len(x) > 4: D_.append(x[4:])
        elif x.endswith("None") and len(x) > 4: A_.append(x[:-4])
        elif x in GLUE: A_.append("=" + GLUE[x][0]); D_.append("=" + GLUE[x][1])
        else: A_.append(x)
    return A_, D_ + list(d)
rev = {t: {k: (v[0], v[1], *unglue(v[2], v[3])) for k, v in r.items()} for t, r in rev.items()}
A = dict(m.ALIAS); A.update(json.load(open(ME / "alias_old.json")) if (ME / "alias_old.json").exists() else {}); ev = []; seen = {}
for t, r in rev.items():
    st, sc = r.get("ST", (None, None, [], [])), r.get("SC", (None, None, [], [])); a, e = st[0] or sc[0], st[1] or sc[1]; S = dict(st_add=set(st[2]), st_del=set(st[3]), sc_add=set(sc[2]), sc_del=set(sc[3]))
    for n in set().union(*S.values()):
        if n[0] == "=": c = n[1:]
        elif n in A: c = A[n]
        else: q = m.toks(n); c = max(ct, key=lambda c: (m.score(q, ct[c]), -abs(len(ct[c]) - len(q)))); c = c if m.score(q, ct[c]) == 1 else ""
        seen[n] = c
        if not c: continue
        fl = "BUY" if n in S["st_add"] or (n in S["sc_add"] and n not in S["st_del"]) else "SELL" if n in S["st_del"] or (n in S["sc_del"] and n not in S["st_add"]) else None
        if fl: ev.append(dict(review=t, announce=a, effective=e, msci_name=n, code=c, flow=fl, lists="+".join(k for k, v in S.items() if n in v)))
print(" | ".join(f"{n}={c}:{nm.get(c, '')[:22]}" for n, c in sorted(seen.items()))[:6000]); w = csv.DictWriter(open(ME / "data/msci_old_events.csv", "w", newline=""), fieldnames=list(ev[0])); w.writeheader(); w.writerows(ev); print("events", len(ev))
