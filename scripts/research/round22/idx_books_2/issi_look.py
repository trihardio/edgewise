"""First look at what the ISSI files hold."""
import pathlib, zipfile, io, re, collections
import html, pypdfium2
Z = pathlib.Path(__file__).parent / "data/issi/z"
def texts(name, raw):
    if name.lower().endswith(".xlsx"):
        z = zipfile.ZipFile(io.BytesIO(raw)); g = lambda n: z.read(n).decode("utf-8", "replace"); si = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", x))) for x in re.findall(r"<si>(.*?)</si>", g("xl/sharedStrings.xml"), re.S)] if "xl/sharedStrings.xml" in z.namelist() else []; o = []
        for n in sorted(x for x in z.namelist() if x.startswith("xl/worksheets/sheet")):
            for row in re.findall(r"<row[^>]*>(.*?)</row>", g(n), re.S): o.append("\t".join(si[int(v)] if "t=\"s\"" in a else v for a, v in re.findall(r"<c ([^>]*[^/])>(?:(?!<\/c>).)*?<v>([^<]*)</v>", row)))
        return "\n".join(o)
    if name.lower().endswith(".pdf"): d = pypdfium2.PdfDocument(raw); return "\n".join(d[i].get_textpage().get_text_range() for i in range(len(d)))
    return ""
out = pathlib.Path(__file__).parent / "data/issi/txt"; out.mkdir(exist_ok=True)
for f in sorted(Z.iterdir()):
    parts = [(f.name, f.read_bytes())]
    if f.suffix == ".zip":
        z = zipfile.ZipFile(f); parts = [(n, z.read(n)) for n in z.namelist() if not n.endswith("/")]
    for n, raw in parts:
        try: t = texts(n, raw)
        except Exception as e: print("ERR", f.name, n, e); continue
        g = f"{f.name[:10]}__{re.sub('[^A-Za-z0-9]+', '_', pathlib.Path(n).stem)[-50:]}.txt"; (out / g).write_text(t, encoding="utf-8"); print(f.name[:10], n[-60:], len(t), "codes", len(set(re.findall(r"\b[A-Z]{4}\b", t))))
