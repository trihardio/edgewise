# from the project folder: sh scripts/research/round22/rule_files/finish.sh  (table, report, clean logs)
D=scripts/research/round22/rule_files
.venv/bin/python $D/table.py
cat $D/report_head.txt $D/data/table.md > $D/report.md
for f in $D/*.log; do sed -i '' -e "s#$PWD/##g" -e "s#$HOME#~#g" "$f"; done
rm -rf $D/__pycache__ $D/peek.py $D/peek2.py $D/data/_tmp.yaml $D/data/_s.csv
