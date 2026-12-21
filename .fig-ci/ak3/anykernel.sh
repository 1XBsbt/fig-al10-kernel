# FIG-AL10 full kernel image installer. AnyKernel3 by osm0sis.
properties() { '
kernel.string=FIG-AL10 @VERSION@ / BakaSU
do.devicecheck=1
do.modules=0
do.systemless=0
do.cleanup=1
do.cleanuponabort=1
device.name1=HWFIG
supported.versions=
supported.patchlevels=
supported.vendorpatchlevels=
'; }

BLOCK=/dev/block/by-name/kernel
[ -e "$BLOCK" ] || BLOCK=/dev/block/bootdevice/by-name/kernel
IS_SLOT_DEVICE=0
PATCH_VBMETA_FLAG=0
kernel_attributes() { :; }
. tools/ak3-core.sh || exit 1
umask 077
target=/dev/block/mmcblk0p31
backupdir=/data/adb/fig-kernel-backups
expected=@SHA256@
image="$AKHOME/kernel.img"
size=25165824
digest() {
  result=$(sha256sum "$1") || return 1
  printf '%s\n' "${result%% *}"
}
check_target() {
  [ "$(getprop ro.product.device)" = HWFIG ] &&
  [ "$(getprop ro.board.platform)" = hi6250 ] &&
  [ -z "$(getprop ro.boot.slot_suffix)$(getprop ro.boot.slot)" ] &&
  [ -b "$target" ] &&
  [ "$(readlink -f "$BLOCK")" = "$target" ] &&
  grep -qx 'PARTNAME=kernel' /sys/class/block/mmcblk0p31/uevent &&
  [ "$(/system/bin/blockdev --getsize64 "$target")" = "$size" ]
}
[ "$(id -u)" = 0 ] && [ "$(getprop sys.boot_completed)" = 1 ] || abort "Run from BakaSU in booted Android."
check_target || abort "Wrong device or kernel partition."
[ -f "$image" ] && [ "$(wc -c < "$image")" -eq "$size" ] &&
  [ "$(digest "$image")" = "$expected" ] || abort "Kernel image verification failed."
current=$(digest "$target") || abort "Cannot read kernel."
if [ "$current" = "$expected" ]; then
  ui_print "Already installed. Verified full partition. No write."
  exit 0
fi
# Only upgrade a recognized FIG installation. A stock or unknown image needs review.
case "$current" in
@ALLOWED@) ;;
*) abort "Unrecognized kernel. No write." ;;
esac
[ "$(/system/bin/blockdev --getro "$target")" = 0 ] || abort "Partition is read-only."
[ -d /data/adb ] && [ ! -L "$backupdir" ] && mkdir -p "$backupdir" &&
  chmod 700 "$backupdir" || abort "Backup storage unavailable."
lock="$backupdir/.writing"
mkdir "$lock" || abort "Another update or an unfinished update exists."
trap 'rm -f "$lock/old.img"; rmdir "$lock"' EXIT
backup="$backupdir/$current.img"
if [ ! -e "$backup" ]; then
  /system/bin/dd if="$target" of="$lock/old.img" bs=1048576 &&
    [ "$(digest "$lock/old.img")" = "$current" ] &&
    mv "$lock/old.img" "$backup" && sync || abort "Backup failed. No write."
fi
[ -f "$backup" ] && [ ! -L "$backup" ] && [ "$(digest "$backup")" = "$current" ] ||
  abort "Backup verification failed. No write."
ui_print "Backup verified: $backup"
check_target && [ "$(digest "$target")" = "$current" ] &&
  [ "$(digest "$image")" = "$expected" ] || abort "Input or partition changed. No write."
write_verify() {
  /system/bin/dd if="$1" of="$target" bs=1048576 &&
    sync && /system/bin/blockdev --flushbufs "$target" &&
    [ "$(digest "$target")" = "$2" ]
}
ui_print "Installing FIG @VERSION@..."
if ! write_verify "$image" "$expected"; then
  ui_print "Write verification failed. Restoring previous kernel..."
  check_target && [ "$(digest "$backup")" = "$current" ] &&
    write_verify "$backup" "$current" && abort "Previous kernel restored and verified."
  abort "RESTORE FAILED. Do not reboot. Keep ADB connected."
fi
ui_print "Full partition SHA-256 verified: $expected"
ui_print "Installation complete. Reboot manually."
