read -p "Company: " c; read -p "Email: " e; read -p "Score: " s
sqlite3 nexra_v16000.db "INSERT INTO leads VALUES (NULL,'nx_core','$c','Global','B2B',NULL,'$e',NULL,NULL,'verified',$s,datetime('now'),'pending');"
bash auto/run_all.sh && bash auto/status.sh
