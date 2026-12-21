"""Normalize only the unused .entry.text alignment bytes of the RC1 object."""
from pathlib import Path
import hashlib
import sys

path = Path(sys.argv[1])
obj = path.read_bytes()
# .entry.text is at ELF file offset 0x800. Its final instruction ends at
# +0x1978. Keep the next two NOPs, and zero the gap up to +0x2000.
start, end = 0x800 + 0x1980, 0x800 + 0x2000
fixed = obj[:start] + bytes(end - start) + obj[end:]
# DWARF contains the absolute build directory. Compare at the RC1 path
# without changing the RC2 debug data stored in the object.
check = fixed.replace(b"/home/builder/fig-ksun/out/v1b-rc2", b"/home/builder/fig-ksun/out/v1b-rc1")
if hashlib.sha256(check).hexdigest() != "dbcd5ac05ecfa416e205beddd8cb06e91ea358faa3f8bcf826e569317f48b4bc":
    raise ValueError("entry.o differs from RC1 outside its alignment padding")
if obj != fixed:
    path.write_bytes(fixed)
print("RC2 entry.o verified against RC1. Nonzero padding bytes:", sum(bool(v) for v in obj[start:end]))
