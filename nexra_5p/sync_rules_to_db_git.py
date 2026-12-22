import os
import csv
import glob
import hashlib
import sqlite3
import subprocess
from datetime import datetime, timezone

RULES_DIR = "branches/compliance"
DB_PATH = "nexra_rules.db"
AUDIT_LOG = "audit/log.txt"

os.makedirs(RULES_DIR, exist_ok=True)
os.makedirs(os.path.dirname(AUDIT_LOG), exist_ok=True)

def sha256_file(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def sync_all():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS governance_rules (
            id TEXT PRIMARY KEY,
            domain TEXT NOT NULL,
            region TEXT NOT NULL,
            rule TEXT NOT NULL,
            source_ref TEXT NOT NULL,
            status TEXT NOT NULL
        )
    ''')

    csv_files = sorted(glob.glob(os.path.join(RULES_DIR, "*.csv")))
    if not csv_files:
        print(f"No CSV files found in {RULES_DIR}/")
        return

    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    audit_entries = []
    total_rows = 0

    for filepath in csv_files:
        filename = os.path.basename(filepath)
        file_hash = sha256_file(filepath)
        audit_entries.append(f"{now_utc} | SYNCED | {filename} | sha256:{file_hash}")

        with open(filepath, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                cur.execute('''
                    INSERT INTO governance_rules (id, domain, region, rule, source_ref, status)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        domain=excluded.domain,
                        region=excluded.region,
                        rule=excluded.rule,
                        source_ref=excluded.source_ref,
                        status=excluded.status
                ''', (
                    row["id"].strip(),
                    row["domain"].strip(),
                    row["region"].strip(),
                    row["rule"].strip(),
                    row["source_ref"].strip(),
                    row["status"].strip()
                ))
                total_rows += 1

    conn.commit()
    conn.close()

    with open(AUDIT_LOG, "a", encoding="utf-8") as log_f:
        for entry in audit_entries:
            log_f.write(entry + "\n")

    print(f"SQLite updated: {total_rows} rules imported from {len(csv_files)} files into {DB_PATH}.")
    print(f"Audit log updated: {AUDIT_LOG}")

    if os.path.isdir(".git"):
        subprocess.run(["git", "add", RULES_DIR, AUDIT_LOG, DB_PATH], check=False)
        subprocess.run(["git", "commit", "-m", "chore(governance): sync all CSV rule sets, audit hashes, and SQLite DB"], check=False)
        print("Git commit completed.")
    else:
        print("Not a git repo; skipped git commit.")

if __name__ == "__main__":
    sync_all()
