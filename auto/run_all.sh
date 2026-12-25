sqlite3 -header -csv nexra_v16000.db "SELECT id,company_name,email,lead_score FROM leads WHERE lead_score >= 80 AND outreach_status='pending';" > auto/hot_leads.csv
cp auto/hot_leads.csv mkt/targets.csv && bash auto/draft_ads.sh
cp nexra_v16000.db backup/nexra_$(date +%F).db && sha256sum auto/hot_leads.csv mkt/targets.csv mkt/drafts.txt >> audit/log.txt
