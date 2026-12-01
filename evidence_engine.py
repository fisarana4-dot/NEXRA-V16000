

import hashlib, json, time, uuid
class EvidenceEngine:
 def __init__(self, d): self.d = d
 def generate_evidence(self):
  c = json.dumps(self.d, sort_keys=True, separators=(",", ":")).encode()
  h=hashlib.sha256(c).hexdigest()
  return {"status":"VALIDATED","hash":h}
