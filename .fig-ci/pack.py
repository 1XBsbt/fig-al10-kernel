"""FIG-AL10 Android boot v0, kernel only. Static fields from the verified RC1 header."""
import gzip, hashlib, re, struct, sys
from pathlib import Path
version = sys.argv[1]
if not re.fullmatch(r'[a-z0-9][a-z0-9.-]{0,30}', version):
    raise ValueError('version')
data = Path('Image.gz').read_bytes()
size = 24 * 1024**2
if not 0 < len(data) <= size-2048:
    raise ValueError('partition capacity')
raw = gzip.decompress(data)
if raw[56:60] != b'ARM\x64' or f'Linux version 4.9.148-FIG-{version} '.encode() not in raw or b'v4.1.0-963810b7' not in raw:
    raise ValueError('ARM64, kernel release or BakaSU mismatch')
header = bytearray(2048)
struct.pack_into('<8s10I', header, 0, b'ANDROID!', len(data), 0x480000, 0, 0x10400000, 0, 0x1300000, 0x7e00000, 2048, 0, 0x1200014a)
cmd = b'loglevel=4 coherent_pool=512K page_tracker=on slub_min_objects=12 unmovable_isolate1=2:192M,3:224M,4:256M printktimer=0xfff0a000,0x534,0x538 androidboot.selinux=enforcing buildvariant=user'
header[64:64+len(cmd)] = cmd
header[576:596] = hashlib.sha1(data+struct.pack('<III',len(data),0,0)).digest()
Path(f'FIG-Kernel-{version}.img').write_bytes((header+data).ljust(size,b'\0'))
