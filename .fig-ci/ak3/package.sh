#!/usr/bin/env bash
set -euo pipefail
dir=$(cd "$(dirname "$0")" && pwd)
version=$1
src=$2
out=$3
python3 -B "$dir/package.py" "$src/FIG-Kernel-$version.img" "$out" "$version"
python3 -B "$dir/test_package.py" "$out/FIG-AL10-$version-AnyKernel3.zip" "$version"
(cd "$out" && sha256sum -c "FIG-AL10-$version-AnyKernel3.zip.sha256")
