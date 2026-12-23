"""Were the export numbers rewritten later? Old archived copies of the corn page against the June 2025 copy."""
import importlib.util, re, time, net, pandas as pd
sp = importlib.util.spec_from_file_location("bignet", net.D.parents[1] / "net.py"); big = importlib.util.module_from_spec(sp); sp.loader.exec_module(big)
def parse(t):
    R = []
    for row in re.findall(r"<tr>\s*(.*?)</tr>", t, re.S | re.I):
        c = [re.sub(r"<[^>]+>|&nbsp;|\s", "", x) for x in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S | re.I)]
        if c and re.fullmatch(r"\d\d/\d\d/\d{4}", c[0]) and len(c) >= 7: R.append([c[0]] + [float(x.replace(",", "").replace("(", "-").replace(")", "") or "nan") for x in c[1:7]])
    d = pd.DataFrame(R, columns="week exp acc net out nnet nout".split()); d["week"] = pd.to_datetime(d.week); return d.groupby("week").last()
if __name__ == "__main__":
    new = parse((net.RAW / "esr" / "h401.htm").read_text(errors="ignore"))
    for u, ts in (("www", "20040217113446"), ("www", "20100206154453"), ("apps", "20170907231926"), ("apps", "20220119071142")):
        f = net.RAW / "esr_old" / f"h401_{ts}.htm"; big.get(f"https://web.archive.org/web/{ts}id_/https://{u}.fas.usda.gov/export-sales/h401.htm", f, timeout=120); old = parse(f.read_text(errors="ignore")); j = old.join(new, lsuffix="_o", how="inner")
        print(ts, "weeks", len(old), str(old.index[-1])[:10] if len(old) else "", {c: f"{(j[c + '_o'] == j[c]).mean():.4f} same, last 26 weeks {(j[c + '_o'] == j[c])[-26:].mean():.2f}" for c in ("exp", "net", "out", "nnet", "nout")}, flush=True); time.sleep(4)
