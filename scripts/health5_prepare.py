"""Prepare an isolated, address-stable PR81 cleanup experiment."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
def strip(bank, first, following, before, after):
    path = root / f"bank{bank}.asm"
    source = path.read_text()
    start = source.index(first + ":\n")
    end = source.index(following, start)
    removed = source[start:end]
    labels = re.findall(r"(?m)^(\w+):", removed)
    live_text = source[:start] + source[end:]
    live_code = "\n".join(line.split(";")[0] for line in live_text.splitlines())
    for label in labels:
        assert not re.search(r"\b" + re.escape(label) + r"\b", live_code), label
    path.write_text(source[:start] + f"; HEALTH V: reserved ROM ${before:04X}..${after-1:04X}\n"
                    + (f"        ORG ${after:04X}\n" if not following.startswith("        ORG") else "")
                    + source[end:])

strip(2, "RangerProxyAI", "ApplySwordDamage:", 0xf2af, 0xf37a)
strip(3, "EdgeMask4", "        ORG $F3A0", 0xf37d, 0xf3a0)
strip(3, "PositionMissile0", "        ORG $F9B2", 0xf9a0, 0xf9b2)
path = root / "build.py"
s = path.read_text().replace('EXPECTED = "1acd9669722eaccf714266d09b72195da9e2dbf77cd1637945e4ad66db6c4531"', 'EXPECTED = ""')
assert s != path.read_text()
path.write_text(s)
