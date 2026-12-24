"""Tamper-evident decision log: each entry carries the hash of the one before it."""
from __future__ import annotations

import hashlib
import json


class Ledger:
    def __init__(self):
        self.entries = []

    def append(self, record: dict) -> str:
        prev = self.entries[-1]["hash"] if self.entries else "genesis"
        body = json.dumps(record, sort_keys=True, default=str)
        h = hashlib.sha256((prev + body).encode()).hexdigest()
        self.entries.append(dict(prev=prev, record=record, hash=h))
        return h

    def verify(self) -> bool:
        prev = "genesis"
        for e in self.entries:
            body = json.dumps(e["record"], sort_keys=True, default=str)
            if e["prev"] != prev or hashlib.sha256((prev + body).encode()).hexdigest() != e["hash"]:
                return False
            prev = e["hash"]
        return True
