import hashlib, json
def h(s): return hashlib.sha256(s.encode()).hexdigest()
prev, ok = "0" * 64, True
for i, line in enumerate(open("audit/chain.jsonl"), 1):
    r = json.loads(line)
    raw = f"{r['ts']}|{r['event']}|{r['detail']}|{prev}"
    if h(raw) != r["chain_hash"]: ok = False; break
    prev = r["chain_hash"]
print("CHAIN_OK" if ok else "CHAIN_FAIL")
