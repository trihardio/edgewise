"""Saved Telegram pages -> data/<channel>.parquet: id, time (UTC), edited flag, text with ' | ' for line breaks."""
import gzip, html, sys; from cc import *
for ch in sys.argv[1:]:
    r = {}
    for f in (D / "tg" / ch).glob("*.html.gz"):
        try: t = gzip.open(f, "rt", encoding="utf8", errors="replace").read()
        except EOFError: continue
        for b in t.split('data-post="')[1:]:
            k = int(re.match(r"[^/]+/(\d+)", b).group(1)); m = re.search(r'class="tgme_widget_message_text[^>]*>(.*?)</div>', b, re.S); d = re.findall(r'<time datetime="([^"]+)" class="time"', b) or re.findall(r'datetime="([^"]+)"', b)
            if m and d: r[k] = (k, d[-1], "edited" in b[b.rfind("tgme_widget_message_meta"):][:200], re.sub(r"[ \xa0]+", " ", html.unescape(re.sub(r"<[^>]*>", "", re.sub(r"<br\s*/?>", " | ", m.group(1))))).strip())
    z = pd.DataFrame(sorted(r.values()), columns=["id", "ts", "edited", "text"]); z["ts"] = pd.to_datetime(z.ts, utc=True); z.to_parquet(D / f"{ch}.parquet"); print(ch, len(z), z.id.min(), z.id.max(), z.ts.min(), z.ts.max(), z.groupby(z.ts.dt.year).size().to_dict(), "edited", z.edited.mean().round(3))
