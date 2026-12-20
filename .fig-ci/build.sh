#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C TZ=UTC
root=/home/builder/fig-ksun
cd "$root"
src=$root/src/fig-v1b
ci=$src/.fig-ci
version=${1:-v1b-rc1}
[[ $version =~ ^[a-z0-9][a-z0-9.-]{0,30}$ && $version != *..* ]]
o=$root/out/$version
a=$root/output
mkdir -p "$a" "$o" tools
test ! -e "$o/.config"
exec > >(tee "$a/build.log") 2>&1
(cd "$ci" && sha256sum -c inputs.sha256)
tar xf "$ci/linaro.tar.xz" -C tools
ln -s gcc-linaro-4.9.4-2017.01-x86_64_aarch64-linux-gnu tools/linaro
tar xzf "$ci/fig-ci-plugins.tar.gz"
git clone -q -b main "$ci/baka.bundle" src/baka
test "$(git -C "$src/KernelSU" rev-parse HEAD)" = 963810b7a14406599ced98b8d64107921b01a951
test -z "$(git -C "$src" status --porcelain)"
git -C "$src" rev-parse HEAD > "$a/build-info.txt"
git -C src/baka rev-parse HEAD >> "$a/build-info.txt"
cp "$ci/config" "$o/.config"
export KBUILD_BUILD_VERSION=1 KBUILD_BUILD_TIMESTAMP="Sat Dec 19 04:45:00 UTC 2026"
export KBUILD_BUILD_HOST=fig-ksun KBUILD_BUILD_USER=builder
if [[ $version != v1b-rc1 ]]; then KBUILD_BUILD_TIMESTAMP="$(git -C "$src" log -1 --format=%cd --date=format:'%a %b %e %T UTC %Y')"; fi
jobs=$(nproc)
if ((jobs > 6)); then jobs=6; fi
replay=()
if [[ $version == v1b-rc1 ]]; then
 # Replay only the five driver build clocks embedded by the original GCC.
 replay+=("CONFIG_MODULE_SIG_KEY=\"$ci/rc1-public.crt\"")
 for spec in nv_base:17 nv_comm:17 nv_partition_img:19 nv_proc:21 version_balong:25; do
   replay+=("CFLAGS_${spec%:*}.o=-Wno-builtin-macro-redefined '-D__DATE__=\"Dec 19 2026\"' '-D__TIME__=\"04:42:${spec#*:}\"'")
 done
fi
build_kernel() {
 make -C "$src" O="$o" ARCH=arm64 CROSS_COMPILE="$root/tools/linaro/bin/aarch64-linux-gnu-" HOSTCC="gcc -fcommon" LOCALVERSION="-FIG-$version" GIT_BIN=true KSU_VERSION=30701 KSU_TAG_NAME=v4.1.0 KSU_COMMIT_SHA=963810b7 KSU_BRANCH_NAME=main -j"$jobs" "${replay[@]}" "$@"
}
build_kernel olddefconfig
cmp "$ci/config" "$o/.config"
if [[ $version == v1b-rc1 ]]; then
 # Old GAS sometimes leaves nonzero bytes after the final two alignment
 # NOPs. Preserve DWARF and reject any change outside RC1's unused tail.
 build_kernel arch/arm64/kernel/entry.o
 python3 "$ci/entry-padding.py" "$o/arch/arm64/kernel/entry.o"
fi
build_kernel Image.gz
cmp "$ci/config" "$o/.config"
grep -Fx "4.9.148-FIG-$version" "$o/include/config/kernel.release"
cp "$o/arch/arm64/boot/Image.gz" "$o/Module.symvers" "$o/System.map" "$ci/config" "$a/"
cd "$a"
python3 "$ci/pack.py" "$version"
sha256sum Image.gz *.img config Module.symvers System.map build-info.txt > SHA256SUMS.txt
cat SHA256SUMS.txt
if [[ $version == v1b-rc1 ]]; then
 echo 'e4fccc4cffedace24b732b9e15cfb623a218bb574b4c22c771929b028aee582d  FIG-Kernel-v1b-rc1.img' | sha256sum -c -
fi
echo BUILD_PASS
