# Edgewise (Lemma in the app)

Rassam's trading platform for IDX stocks, US stocks, crypto, forex and commodities. The goal is profit. Think big, try
bold things, use any market, method or tool. Old research verdicts are information, not bans: retry anything with a better idea.

**What keeps a number true** (a backtest that breaks one of these is wrong, not bold):
- A signal uses only data that existed at that moment, and fills at a price that was available after it.
- Fees, slippage, funding and ticks are charged. Delisted names stay in.
- Say how many versions were tried and which years picked the winner.

**Orders are paper only.** Secrets stay in `.env`.

**Where things are:** `strategies/` YAML rules · `src/edgewise/` Python (`backtest/`, `forwardtest/`, `data/`, `screener/`, `api/`) ·
`agents/` bots · `ui/` app (look: `ui/DESIGN.md`) · `scripts/research/` rounds · `vault/` notes · `config/` settings.
**Past work:** `vault/00-System/Start Here.md`, then `PYTHONPATH=src .venv/bin/python -m edgewise recall "words"`.
**Commands:** `make help`. After agent or tool changes `make map`; before a commit `make check` and `make test`; after backend
changes `make api-reload`.

The long version of this file is in `docs/archive/pre-strip-2026-12-22/`.
