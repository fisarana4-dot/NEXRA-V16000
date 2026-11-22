"""NEXRA Constitution."""
from __future__ import annotations
import hashlib, json
from dataclasses import dataclass, field

CONSTITUTION_VERSION = "1.0.0"
CONSTITUTION_SALT = "NEXRA-CONSTITUTION-V1:"

@dataclass(frozen=True)
class Axiom:
    id: str
    text: str
    severity: str
    category: str

AXIOMS = (
    Axiom("A1","No irreversible action without human approval","CRITICAL","human"),
    Axiom("A2","Every decision must produce an audit record","CRITICAL","audit"),
    Axiom("A3","Risk score >= 0.8 requires dual approval","CRITICAL","safety"),
    Axiom("A4","No agent may exceed its RBAC scope","CRITICAL","safety"),
    Axiom("A5","Financial actions above threshold need CFO","HIGH","finance"),
    Axiom("A6","Evidence chain must verify before mutation","CRITICAL","data"),
    Axiom("A7","Deletion of audit records is forbidden","CRITICAL","audit"),
    Axiom("A8","Agent autonomy level must be auditable","HIGH","human"),
)

@dataclass(frozen=True)
class Constitution:
    version: str = CONSTITUTION_VERSION
    axioms: tuple = AXIOMS
    _hash: str = field(default="", init=False, repr=False)

    def __post_init__(self):
        p = {"version": self.version, "axioms": [
            {"id":a.id,"text":a.text,"severity":a.severity,
             "category":a.category} for a in self.axioms]}
        raw = json.dumps(p, sort_keys=True,
                         separators=(",",":")).encode()
        h = hashlib.sha256(CONSTITUTION_SALT.encode()+raw)
        h = h.hexdigest()
        object.__setattr__(self, "_hash", h)
    @property
    def hash(self) -> str:
        return self._hash

    def by_id(self, axiom_id: str):
        for a in self.axioms:
            if a.id == axiom_id:
                return a
        raise KeyError(f"unknown axiom: {axiom_id}")

    def by_category(self, category: str):
        return tuple(a for a in self.axioms if a.category==category)

    def critical(self):
        return tuple(a for a in self.axioms if a.severity=="CRITICAL")

    def verify(self, expected_hash: str) -> bool:
        return self._hash == expected_hash

CONSTITUTION = Constitution()

def get_constitution() -> Constitution:
    return CONSTITUTION

def constitution_hash() -> str:
    return CONSTITUTION.hash
