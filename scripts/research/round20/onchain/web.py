"""JSON over the shared downloader (net.py: one file at a time, capped speed), gzip, optional copy on disk so a dropped run goes on where it stopped."""
import gzip, json, sys, pathlib, time, urllib.error, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import net  # noqa: E402


def _direct(url):
    for n in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers={**net.AGENT, "Accept-Encoding": "gzip"}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 502, 503, 504) or n == 4: raise
        except OSError:
            if n == 4: raise
        time.sleep(5 * 2 ** n)


def js(url, keep=None, small=False):
    """keep: file path; a kept answer is not fetched again. small: under about 300 KB, asked for directly instead of queueing behind the large files. None when the server says there is no such thing."""
    if keep and pathlib.Path(keep).exists(): return json.loads(gzip.decompress(pathlib.Path(keep).read_bytes()))
    try: b = _direct(url) if small else net.get(url, headers={"Accept-Encoding": "gzip"}, timeout=120, tries=7)
    except urllib.error.HTTPError as e:
        if e.code in (400, 403, 404, 500): return None
        raise
    b = gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b; x = json.loads(b)
    if keep: k = pathlib.Path(keep); k.parent.mkdir(parents=True, exist_ok=True); t = k.with_suffix(".part"); t.write_bytes(gzip.compress(b, 5)); t.replace(k)
    return x
