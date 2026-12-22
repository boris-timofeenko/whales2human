"""Verify the upstream modules before using them in a cross-check."""

from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HASHES = {
    "third_click.py": "5c79b0ff88474fdea353650484e468c001230f153dc04029af4e3641ea5256cd",
    "risk-availability/quick.py": "ab816d4f20ae6d50e64ae5feafefc4a15550fd5a129d2bd7d9de53449856f2d4",
    "mismatch-risk/score.py": "7e0ca01bff433d49cb74d06b5227b630009fa0846578cefc9ee6096d5b560097",
}


def checked(*modules):
    for name in modules:
        if sha256((ROOT / name).read_bytes()).hexdigest() != HASHES[name]:
            raise ValueError("Unexpected upstream source: " + name)
    return ROOT
