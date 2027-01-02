"""Offline structural checks, not validation of semantic truth."""
import json
import re
from pathlib import Path
if not __debug__:
    raise RuntimeError("enable assertions")
root = Path(__file__).resolve().parent
seen = set()
inventory = {}
for split, count in (("routing-train",32),("routing-eval",32),("contrasts-eval",64),
                     ("archive-train",32),("archive-eval",64),("inventory-train",32),("inventory-eval",96)):
    rows = (root/("fw-"+split+".jsonl")).read_text(encoding="utf8").splitlines()
    assert len(rows) == count
    for line in rows:
        row = json.loads(line)
        assert set(row) == {"input","reference"}
        text, gold = row["input"], row["reference"]
        assert text and text not in seen
        seen.add(text)
        if split.startswith(("routing","contrasts")):
            assert gold in ("COMPUTE","INTERPRET","REVIEW")
        elif gold != "REVIEW":
            assert re.fullmatch(r"[A-F]\+[A-F]",gold) and gold[0] != gold[2]
        if split == "inventory-eval":
            parts = tuple(text.splitlines()[1:])
            assert [p[:3] for p in parts] == ["A: ","B: ","C: ","D: "]
            inventory[tuple(p[3:] for p in parts)] = gold
for parts,gold in inventory.items():
    assert inventory[parts[::-1]] == gold.translate(str.maketrans("ABCD","DCBA"))
print(len(seen),"unique synthetic inputs,",len(inventory)//2,"inventory reversal pairs")
