cd "."
for f in "$@"; do .venv/bin/python scripts/research/round20/crypto_regime/$f.py > scripts/research/round20/crypto_regime/data/$f.log 2>&1; done
