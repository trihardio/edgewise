# monthly sales of the names the MOPS pages leave out, from FinMind's open endpoint (no token), one small request at a time
cd "$(dirname "$0")/data/fm"
for c in 1101 2330 3008 $(tail -n +2 ../need.csv | cut -d, -f1); do
 [ -s $c.json ] && continue
 code=$(curl -s -m 40 -A paper-research-reader "https://api.finmindtrade.com/api/v4/data?dataset=TaiwanStockMonthRevenue&data_id=$c&start_date=2003-01-01&end_date=2026-12-23" -o t.tmp -w "%{http_code}")
 if [ "$code" = 200 ]; then mv t.tmp $c.json; else echo "$c $code $(head -c 200 t.tmp)"; [ "$code" = 402 ] && sleep 600; [ "$code" = 403 ] && exit; fi
 sleep 4
done
echo done
