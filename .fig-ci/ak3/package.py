"""Package a complete verified HWFIG kernel partition, with no filesystem globbing."""
from pathlib import Path
from hashlib import sha256, sha1
import gzip, re, struct, sys, zipfile
HERE = Path(__file__).resolve().parent
# Archived, flash-tested FIG kernel partitions, SHA-256 of all 24 MiB.
KNOWN = {
    "v1a": "af5fd73abecd9eb28e6d17ed9bc6d120f5bb79e14d075900cd646c04a7c71e2b",
    "v1a.1-rc1": "7ff27d0ab352a217c3b8e6168d028c2bf7e8f6cfffcb14669cc56d467f7de398",
    "v1a.2": "e5a6ff6744888e74e203c2362698e9e65e27439d922b021205044798f054fc6b",
    "v1b-rc1": "e4fccc4cffedace24b732b9e15cfb623a218bb574b4c22c771929b028aee582d",
    "v1b-rc2": "8a7040ac1449586dc46ddcc64b24bae0a162165bd6cce53e584c8a0f27acf1da",
    "v1c-rc1": "bd47ed538a0766413521c6d31c7a44ee97028bff059d508eff7258570c7808f6",
    "v1c.1-rc1": "d6cc09659f14dd5b6740bb967af9deb7ef2c101931d748b17e51cf6736a358a7",
    "v1c.2-rc1": "b77a35d3a34dde5694433310b058106a0d7c2bc0f59933a63d6dd1e52df048c9",
    "v1c.2-rc2": "2e558ddf816aa9db370a230c8836a6084b3f0d756655025f86bbb7af665a481b",
    "v1c.2-rc3": "364904e02f49876c84d19daa0ecd1329b0f638cf1d805eccf02fa050c9f27348",
    "v1c.2-rc4": "f4ca73da8d607a39f1a7a530dff3d096c58e4594915fc0a38dcff5235cd8f562",
    "v1c.2-rc5": "2e0d76fe24d87a1d59d451bf10445d0a847ec955f77a724bbf886e974ff1fae8",
    "v1c.2-rc6": "661b153226ed92e3b62215ba5db7fdc79e79b8a5fc66157fe0f57771070f4e1f",
    "v1c.2-rc7": "7dd9a0c77faa9ffe5044ff23cdbe954efea7c1dab34e35b3e00b1e0b068fe05a",
}
def require(ok, reason):
    if not ok:
        raise ValueError(reason)
def digest(data):
    return sha256(data).hexdigest()
def inputs():
    files = {}
    for line in (HERE/'upstream.sha256').read_text().splitlines():
        checksum, name = line.split()
        blob = (HERE/'upstream'/name).read_bytes()
        require(digest(blob) == checksum, name)
        files[name] = blob
    return files
def validate(img, version):
    require(re.fullmatch('[a-z0-9][a-z0-9.-]{0,30}',version) and '..' not in version, 'version')
    require(len(img)==25165824 and img[:8]==b'ANDROID!', 'p31 size or header')
    n=struct.unpack_from('<I',img,8)[0]
    require(0<n<=len(img)-2048 and not any(img[2048+n:]), 'bounds or padding')
    require(digest(img[12:576]+img[608:2048])=='5864973d042c671abbe9275eeaf0c16402d3b2ea8da58b3c9d4ef542c13f877b', 'unexpected static boot fields')
    k=img[2048:2048+n]
    require(img[576:608]==sha1(k+struct.pack('<III',n,0,0)).digest()+bytes(12),'boot ID')
    raw=gzip.decompress(k)
    require(raw[56:60]==b'ARM\x64' and f'Linux version 4.9.148-FIG-{version} '.encode() in raw,'kernel identity')
    if version in KNOWN:
        require(digest(img)==KNOWN[version], 'reserved version requires the accepted image')
    return digest(img)
def package(src, dest, version):
    img=src.read_bytes()
    h=validate(img,version)
    files=inputs()
    code=(HERE/'anykernel.sh').read_text().replace('@SHA256@',h).replace('@VERSION@',version)
    files['anykernel.sh']=code.replace('@ALLOWED@','|'.join(KNOWN.values())).encode()
    files['kernel.img']=img
    files['FIG-SOURCE.txt']=('FIG-AL10 '+version+'\nhttps://github.com/1XBsbt/fig-al10-kernel\n'
        'AnyKernel3 by osm0sis and contributors\nhttps://github.com/osm0sis/AnyKernel3/tree/41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1\n'
        'kernel.img SHA-256 '+h+'\n').encode()
    dest.mkdir(exist_ok=True,parents=True)
    out=dest/f'FIG-AL10-{version}-AnyKernel3.zip'
    with zipfile.ZipFile(out,'w') as z:
        for name,data in sorted(files.items()):
            info=zipfile.ZipInfo(name,(2026,1,1,0,0,0))
            info.create_system=3
            mode=0o100755 if name.startswith('tools/') or name.endswith(('update-binary','.sh')) else 0o100644
            info.external_attr=mode<<16
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(out) as z:
        require(z.testzip() is None and sorted(files)==sorted(z.namelist()),'ZIP integrity')
        for name,data in files.items():
            require(z.read(name)==data,name)
    (dest/(out.name+'.sha256')).write_bytes(f'{digest(out.read_bytes())}  {out.name}\n'.encode())
    print(out,h,digest(out.read_bytes()))
    return out
if __name__=='__main__':
    package(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
