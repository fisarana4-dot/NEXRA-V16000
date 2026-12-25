echo "=== OUTREACH DRAFTS ($(date +%F)) ===" > mkt/drafts.txt
tail -n +2 mkt/targets.csv | tr -d "\r\"" | while IFS=, read i c e s; do
t=$(sqlite3 nexra_v16000.db "SELECT COALESCE(sector,'general') FROM leads WHERE email='$e' LIMIT 1;")
tpl="mkt/outreach_${t}.txt"; [ ! -f "$tpl" ] && tpl="mkt/outreach.txt"
echo "To: $e ($c | Score: $s | $t)" >> mkt/drafts.txt
cat "$tpl" >> mkt/drafts.txt; echo "---" >> mkt/drafts.txt; done
