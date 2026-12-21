"""Run installer logic on disposable files. No root, no real devices."""
import os,sys,tempfile,subprocess,zipfile,shutil
from pathlib import Path
from package import digest,require,validate,inputs
archive=Path(sys.argv[1])
version=sys.argv[2]
shell=shutil.which('bash') if os.name!='nt' else 'D:/Program Files/Git/usr/bin/bash.exe'
with zipfile.ZipFile(archive) as z:
    require(z.testzip() is None,'bad CRC')
    require(sorted(z.namelist())==sorted([*inputs(),'anykernel.sh','kernel.img','FIG-SOURCE.txt']),'extra or missing files')
    for name,data in inputs().items():
        require(z.read(name)==data,'AK3 content')
    for name in ('META-INF/com/google/android/update-binary','tools/busybox','anykernel.sh'):
        require(z.getinfo(name).external_attr>>16==0o100755,name)
    img=z.read('kernel.img')
    h=validate(img,version)
    code=z.read('anykernel.sh').decode()
    require(h in code and 'device.name1=HWFIG' in code,'manifest')
    for n in ('anykernel.sh','tools/ak3-core.sh','META-INF/com/google/android/update-binary'):
        subprocess.run([shell,'-n'],input=z.read(n),check=True)
# Substitute the OS boundary only. Production ZIP has no test mode.
old=b'FIG-test-old'.ljust(len(img),b'0')
base=digest(old)
code=code.replace('case "$current" in\n','case "$current" in\n'+base+'|')
code=code.replace('/dev/block/','mock/').replace('/data/adb','mock/adb').replace('/sys/class/block/','mock/sys/').replace('/system/bin/blockdev','blockdev').replace('/system/bin/dd','fake_dd').replace('[ -b "$target" ]','[ -f "$target" ]')
require('/dev/block/' not in code and '/system/bin/' not in code,'isolation')
mock="""PATH=/usr/bin:/bin
AKHOME=.
ui_print() { echo "$*"; }
abort() { echo "$*"; exit 1; }
id() { echo 0; }
getprop() {
 case "$1" in
 sys.boot_completed) echo 1;;
 ro.product.device) if [ "$CASE" = device ]; then echo other; else echo HWFIG; fi;;
 ro.board.platform) echo hi6250;;
 ro.boot.slot_suffix) if [ "$CASE" = slot ]; then echo _a; fi;;
 esac
}
readlink() { if [ "$CASE" = mapping ]; then echo mock/wrong; else echo mock/mmcblk0p31; fi; }
sync() { :; }
blockdev() {
 case "$1" in
 --getsize64) if [ "$CASE" = size ]; then echo 1; else echo 25165824; fi;;
 --getro) if [ "$CASE" = readonly ]; then echo 1; else echo 0; fi;;
 --flushbufs) return 0;;
 esac
}
fake_dd() {
 local src=${1#if=} dst=${2#of=}
 if [ "$dst" = "$target" ]; then
   echo write >> writes
   if [ "$CASE" = restore ] && [ "$src" = "$image" ]; then echo partial > "$dst"; return 0; fi
 elif [ "$CASE" = backup ]; then return 1; fi
 cp "$src" "$dst"
}
"""
for case in ['same','upgrade','fallback','device','slot','size','mapping','readonly','backup','badimage','unknown','restore']:
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for folder in ('tools','mock/adb','mock/sys/mmcblk0p31','mock/bootdevice/by-name','mock/by-name'):
            (d/folder).mkdir(parents=True,exist_ok=True)
        (d/'tools/ak3-core.sh').write_text(mock)
        (d/'mock/sys/mmcblk0p31/uevent').write_bytes(b'PARTNAME=kernel\n')
        (d/('mock/bootdevice/by-name/kernel' if case=='fallback' else 'mock/by-name/kernel')).touch()
        (d/'kernel.img').write_bytes(old if case=='badimage' else img)
        target=d/'mock/mmcblk0p31'
        before=img if case=='same' else bytes(len(img)) if case=='unknown' else old
        target.write_bytes(before)
        result=subprocess.run([shell,'--noprofile','--norc','-s'],cwd=d,input=code,text=True,capture_output=True,env={**os.environ,'CASE':case})
        upgrade=case in ('upgrade','fallback')
        require((result.returncode==0)==(upgrade or case=='same'),(case,result.stdout,result.stderr))
        require(target.read_bytes()==(img if upgrade else before),case)
        writes=len((d/'writes').read_text().splitlines()) if (d/'writes').exists() else 0
        require(writes==(2 if case=='restore' else int(upgrade)),case)
        if writes:
            require((d/'mock/adb/fig-kernel-backups'/(base+'.img')).read_bytes()==old,'invalid backup')
        if case=='restore':
            require('restored and verified' in result.stdout,'rollback')
        print('PASS',case)
