import os,sqlite3,sync_rules_to_db_git as s
def test_rules():
 assert len(os.listdir("branches/compliance"))>=4
 s.sync_all(); assert sqlite3.connect("nexra_rules.db").execute("SELECT COUNT(*) FROM governance_rules").fetchone()[0]==16
