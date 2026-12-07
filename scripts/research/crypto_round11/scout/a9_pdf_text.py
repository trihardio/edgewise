"""Scout: crude text pull from the Binance Vision terms PDF (no PDF library installed): inflate streams, join Tj/TJ strings."""
import re, zlib
import probe_lib as P
b = (P.PROBE / "Binance_Vision-Terms_of_Use.pdf").read_bytes()
out = []
for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", b, re.S):
    try:
        d = zlib.decompress(m.group(1))
    except Exception:
        continue
    if b"BT" not in d:
        continue
    for blk in re.findall(rb"\[(.*?)\]\s*TJ|\((.*?)\)\s*Tj", d, re.S):
        s = blk[0] or blk[1]
        parts = re.findall(rb"\((.*?)(?<!\\)\)", s, re.S) if blk[0] else [s]
        out.append(b"".join(parts).decode("latin-1", "ignore"))
t = re.sub(r"\s+", " ", " ".join(out))
(P.OUT / "binance_vision_terms_pdf.txt").write_text(t)
print(len(t), "chars")
print(t[:300])
for s in re.split(r"(?<=[.;])\s", t):
    if re.search(r"automat|scrap|robot|crawl|commercial|redistribut|personal|rate limit|excessive", s, re.I):
        print("  -", s[:400])
