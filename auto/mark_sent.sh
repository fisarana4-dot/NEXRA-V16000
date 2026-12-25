read -p "Sent Email: " e
sqlite3 nexra_v16000.db "UPDATE leads SET outreach_status='sent' WHERE email='$e';"
bash auto/run_all.sh
