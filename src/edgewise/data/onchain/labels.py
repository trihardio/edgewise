"""Who owns a wallet, as far as free data can tell: the labels behind the Insider screen's exchange flows.

No free source labels exchange wallets live (CryptoQuant, Whale Alert and Arkham need a key or a plan), so three
layers stand in for one, best first:
1. GraphSense TagPacks (github.com/graphsense/graphsense-tagpacks, MIT): exchange reserve wallets the exchanges
   disclosed, WalletExplorer and Etherscan exchange tags, mining pools, an ETF, and risk lists (OFAC, Lazarus,
   ransomware, hacks, the USDT blacklist). `make onchain-labels` fetches the packs named in config/onchain.yaml at
   one pinned commit. Most date from 2021-2023 and exchanges rotate wallets, so coverage is partial.
2. Drop-in files: every BTC or EVM address in a .csv, .tsv or .txt under data/onchain/labels/ belongs to the
   exchange the file is named after (binance.csv -> Binance). Binance's proof-of-reserves list needs a login.
3. Learned: when a transaction spends from a labelled exchange wallet, its other inputs belong to that exchange too
   (common-input ownership). Never from CoinJoin-shaped transactions, which mix owners.
A wallet with no label is unknown, never guessed.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import threading
import urllib.request
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[4]
DIR = ROOT / "data" / "onchain"
PACKS = DIR / "tagpacks"
DROP = DIR / "labels"
LEARNED = DIR / "learned.json"
CONFIG = ROOT / "config" / "onchain.yaml"
BTC_RE = re.compile(r"^(?:[13][a-km-zA-HJ-NP-Z1-9]{25,34}|bc1[ac-hj-np-z02-9]{8,87})$")
EVM_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
MAX_PACK = 8 * 2**20     # the biggest pack fetched (miners) is about 4 MB
MAX_DROP = 32 * 2**20
MAX_LEARNED = 200_000
KINDS = {"exchange": "exchange", "miner": "miner", "mining_service": "miner", "wallet_service": "service"}
Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)  # safe loading only: a pack is data, never code


@dataclass(frozen=True)
class Label:
    owner: str             # "Binance", "Huobi.com", "Poolin"
    kind: str              # exchange | miner | etf | service | risk | other
    source: str            # "graphsense:<pack>", "file:<name>" or "learned"
    risk: str | None = None  # why the wallet is flagged, when it is on a risk list


def config() -> dict[str, Any]:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8"))


def norm(addr: str) -> str:
    """EVM addresses compare lower-case; Bitcoin base58 is case-sensitive and bech32 is already lower-case."""
    return addr.lower() if addr.startswith("0x") else addr


def is_address(s: str) -> bool:
    return bool(BTC_RE.match(s) or EVM_RE.match(s))


def _owner(t: dict[str, Any]) -> str:
    actor = str(t.get("actor") or "").strip()
    if actor:
        return actor.replace("_", " ").title()
    label = re.sub(r"\s+\d+$", "", str(t.get("label") or "").strip())  # "Binance 14" -> "Binance"
    return label or "unnamed"


def pack_labels(name: str, doc: dict[str, Any], kind: str | None, risk: bool) -> Iterator[tuple[str, Label]]:
    """The labels in one TagPack. Tag fields override the pack header's."""
    head = {k: v for k, v in doc.items() if k != "tags"}
    reason = str(head.get("label") or head.get("title") or name) if risk else None
    for tag in doc.get("tags") or []:
        if not isinstance(tag, dict):
            continue
        t = {**head, **tag}
        addr = str(t.get("address") or "").strip()
        if not is_address(addr):
            continue
        if re.search(r"\(\w+\)$", str(t.get("label") or "")):  # Etherscan's exchange page also lists exchange tokens
            continue
        k = "risk" if risk else KINDS.get(str(t.get("category") or ""), "other") if kind in (None, "auto") else kind
        yield norm(addr), Label(_owner(t), k, f"graphsense:{name}", reason)


def drop_in_labels(folder: Path = DROP) -> Iterator[tuple[str, Label]]:
    """Addresses in files Rassam drops in; the file's name is the exchange."""
    if not folder.is_dir():
        return
    for p in sorted(folder.iterdir()):
        if p.suffix.lower() not in (".csv", ".tsv", ".txt") or p.stat().st_size > MAX_DROP:
            continue
        owner = re.sub(r"[-_]+", " ", p.stem).strip().title()
        for tok in re.split(r"[\s,;\"'|]+", p.read_text(encoding="utf-8", errors="ignore")):
            if is_address(tok):
                yield norm(tok), Label(owner, "exchange", f"file:{p.name}")


def merge(a: Label, b: Label) -> Label:
    """One wallet on two lists: keep the owner of the non-risk label and the risk reason of either."""
    base = b if a.kind == "risk" and b.kind != "risk" else a
    return replace(base, risk=a.risk or b.risk)


class Book:
    """Every label in memory (about 100k wallets), plus the learned ones, saved to data/onchain/learned.json."""

    def __init__(self, folder: Path = PACKS, drop: Path = DROP, learned: Path = LEARNED) -> None:
        self.learned_path = learned
        self.lock = threading.Lock()
        self.known: dict[str, Label] = {}
        cfg = config()["labels"]
        risky = set(cfg.get("risk") or [])
        for name in [*cfg.get("packs", {}), *risky]:
            path = folder / f"{name}.yaml"
            if path.is_file():
                doc = yaml.load(path.read_bytes(), Loader=Loader) or {}
                self.add(pack_labels(name, doc, cfg.get("packs", {}).get(name), name in risky))
        self.add(drop_in_labels(drop))
        self.learned: dict[str, str] = {}
        if learned.is_file():
            with self.lock:
                self.learned = {k: v for k, v in json.loads(learned.read_text(encoding="utf-8")).items() if is_address(k)}
        self.dirty = False
        self.kinds: dict[str, int] = {}
        for lab in self.known.values():
            self.kinds[lab.kind] = self.kinds.get(lab.kind, 0) + 1
        man = folder / "manifest.json"
        self.meta = json.loads(man.read_text(encoding="utf-8")) if man.is_file() else {}

    def add(self, pairs: Iterable[tuple[str, Label]]) -> None:
        for addr, lab in pairs:
            old = self.known.get(addr)
            self.known[addr] = merge(old, lab) if old else lab

    def get(self, addr: str | None) -> Label | None:
        if not addr:
            return None
        a = norm(addr)
        if a in self.known:
            return self.known[a]
        owner = self.learned.get(a)
        return Label(owner, "exchange", "learned") if owner else None

    def learn(self, addrs: Iterable[str], owner: str) -> int:
        """Label the other inputs of a transaction that spent from `owner`'s wallet. Returns how many were new."""
        n = 0
        with self.lock:
            for a in addrs:
                a = norm(a)
                if a not in self.known and a not in self.learned and len(self.learned) < MAX_LEARNED and is_address(a):
                    self.learned[a] = owner
                    n += 1
            self.dirty = self.dirty or n > 0
        return n

    def save(self) -> None:
        with self.lock:
            if not self.dirty:
                return
            self.learned_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.learned_path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.learned), encoding="utf-8")
            os.replace(tmp, self.learned_path)
            self.dirty = False

    def stats(self) -> dict[str, Any]:
        return {"wallets": len(self.known), "kinds": self.kinds, "learned": len(self.learned),
                "commit": self.meta.get("commit"), "fetched": self.meta.get("fetched"), "packs": len(self.meta.get("files", {}))}


_book: Book | None = None
_book_lock = threading.Lock()


def book() -> Book:
    global _book
    with _book_lock:
        if _book is None:
            _book = Book()
        return _book


def fetch(log: Any = print) -> dict[str, Any]:
    """Download the configured TagPacks at the pinned commit into data/onchain/tagpacks/ (`make onchain-labels`).
    Each file is size-capped and must parse as YAML before it is saved; its sha256 goes in manifest.json."""
    global _book
    import time

    cfg = config()["labels"]
    PACKS.mkdir(parents=True, exist_ok=True)
    files: dict[str, Any] = {}
    for name in [*cfg["packs"], *cfg["risk"]]:
        url = f"https://raw.githubusercontent.com/{cfg['repo']}/{cfg['commit']}/packs/{name}.yaml"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Edgewise"}), timeout=60) as r:
            raw = r.read(MAX_PACK + 1)
        if len(raw) > MAX_PACK:
            raise ValueError(f"{name}.yaml is over {MAX_PACK} bytes: not saved")
        if not isinstance(yaml.load(raw, Loader=Loader), dict):
            raise TypeError(f"{name}.yaml is not a TagPack: not saved")
        (PACKS / f"{name}.yaml").write_bytes(raw)
        files[name] = {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
        log(f"  {name}: {len(raw):,} bytes")
    meta = {"repo": cfg["repo"], "commit": cfg["commit"], "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "files": files}
    (PACKS / "manifest.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    with _book_lock:
        _book = None
    return book().stats()
