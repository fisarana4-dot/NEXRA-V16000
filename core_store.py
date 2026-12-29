import hashlib, json, os, time
def sha256_str(s):
    return hashlib.sha256(s.encode()).hexdigest()
def get_cache(p):
    f = f"cache/{sha256_str(p)}.json"
    return json.load(open(f)) if os.path.exists(f) else None
def set_cache(p, r, src="local"):
    h = sha256_str(p)
    d = {"ts": int(time.time()), "hash": h, "source": src, "reply": r}
    json.dump(d, open(f"cache/{h}.json", "w"), ensure_ascii=False)
    log_event("CACHE_SAVE", h)
def log_event(ev, det):
    prev = "0" * 64
    if os.path.exists("audit/chain.jsonl"):
        L = open("audit/chain.jsonl").read().splitlines()
        if L: prev = json.loads(L[-1])["chain_hash"]
    ts = int(time.time())
    rec = {"ts": ts, "event": ev, "detail": det}
    rec["chain_hash"] = sha256_str(f"{ts}|{ev}|{det}|{prev}")
    open("audit/chain.jsonl", "a").write(json.dumps(rec) + "\n")
