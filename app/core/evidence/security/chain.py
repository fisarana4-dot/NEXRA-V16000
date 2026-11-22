import os, json, fcntl, stat
from .canonical import evidence_hash, canonical_bytes
def append_record(path, data):
    path = os.fspath(path)
    flags = os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW
    fd = os.open(path, flags | os.O_APPEND, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("NOT_REGULAR_FILE")
        os.fchmod(fd, 0o600)
        records, prev = _read_and_verify(fd)
        record = {"seq": len(records)+1, "prev_hash": prev, "data": data}
        digest = evidence_hash(record)
        envelope = {"record": record, "hash": digest}
        line = canonical_bytes(envelope) + b"\n"
        view = memoryview(line)
        while view:
            n = os.write(fd, view)
            if n <= 0: raise OSError("SHORT_WRITE")
            view = view[n:]
        os.fsync(fd)
        return envelope
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
def _read_and_verify(fd):
    os.lseek(fd, 0, os.SEEK_SET)
    chunks = []
    while True:
        block = os.read(fd, 65536)
        if not block: break
        chunks.append(block)
    raw = b"".join(chunks)
    records = []
    prev = "0" * 64
    if raw and not raw.endswith(b"\n"):
        raise ValueError("TRUNCATED_FINAL_LINE")
    for index, line in enumerate(raw.splitlines(), 1):
