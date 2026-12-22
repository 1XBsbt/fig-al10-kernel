#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C TZ=UTC
root=/home/builder/fig-ksun
cd "$root"
src=$root/src/fig-v1b
ci=$src/.fig-ci
version=${1:-v1b-rc2}
[[ $version != v1b-rc1 ]]
[[ $version =~ ^[a-z0-9][a-z0-9.-]{0,30}$ && $version != *..* ]]
if [[ $version == v1b-rc2 ]]; then
 # Keep the DWARF path fixed for the verified entry.o comparison.
 o=$root/out/v1b-rc2
else
 o=$root/out/$version
fi
a=$root/output
mkdir -p "$a" "$o" tools
test ! -e "$o/.config"
exec > >(tee "$a/build.log") 2>&1
(cd "$ci" && sha256sum -c inputs.sha256)
tar xf "$ci/linaro.tar.xz" -C tools
ln -s gcc-linaro-4.9.4-2017.01-x86_64_aarch64-linux-gnu tools/linaro
tar xzf "$ci/fig-ci-plugins.tar.gz"
git clone -q -b main "$ci/baka.bundle" src/baka
git -C src/baka fetch "$ci/baka-v1.bundle" fig-upstream-v1
git -C src/baka merge --ff-only FETCH_HEAD
test "$(git -C "$src/KernelSU" rev-parse HEAD)" = 5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac
test "$(git -C src/baka rev-list --count HEAD)" = 4641
if [[ -f "$ci/patches/bakasu-seccomp-allow-4.9.patch" ]]; then
 git -C src/baka apply --check "$ci/patches/bakasu-seccomp-allow-4.9.patch"
 git -C src/baka apply "$ci/patches/bakasu-seccomp-allow-4.9.patch"
fi
test -z "$(git -C "$src" status --porcelain)"
git -C "$src" rev-parse HEAD > "$a/build-info.txt"
git -C src/baka rev-parse HEAD >> "$a/build-info.txt"
cp "$ci/config" "$o/.config"
export KBUILD_BUILD_VERSION=1 KBUILD_BUILD_HOST=fig-ksun KBUILD_BUILD_USER=builder
KBUILD_BUILD_TIMESTAMP="$(git -C "$src" log -1 --format=%cd --date=format-local:'%a %b %e %T UTC %Y')"
export KBUILD_BUILD_TIMESTAMP
jobs=$(nproc)
if ((jobs > 6)); then jobs=6; fi
build_kernel() {
 make -C "$src" O="$o" ARCH=arm64 CROSS_COMPILE="$root/tools/linaro/bin/aarch64-linux-gnu-" HOSTCC="gcc -fcommon" LOCALVERSION="-FIG-$version" GIT_BIN=true KSU_VERSION=35341 KSU_TAG_NAME=v1.0.0 KSU_COMMIT_SHA=5a0e8dd6 KSU_BRANCH_NAME=main -j"$jobs" "$@"
}
build_kernel olddefconfig
cmp "$ci/config" "$o/.config"
if [[ $version == v1b-rc2 ]]; then
 # RC2 keeps RC1 entry.S. Check the full object after normalizing GAS padding.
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
echo BUILD_PASS
