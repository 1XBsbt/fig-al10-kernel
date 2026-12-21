# FIG-AL10 AnyKernel3

The files in upstream/ are unmodified copies of [AnyKernel3 by osm0sis](https://github.com/osm0sis/AnyKernel3/tree/41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1). The package includes the upstream LICENSE, BusyBox, core script and installation metadata. The FIG-specific anykernel.sh uses the complete p31 image, with no ramdisk repacking. The stock AnyKernel3 updater is retained.

Build from the repository root with `bash .fig-ci/ak3/package.sh v1b-rc2 INPUT OUTPUT`. INPUT must contain the original FIG-Kernel-v1b-rc2.img. The packager checks the accepted image digest, Android v0 header, boot ID, compressed ARM64 payload, version string and zero padding. Tests use disposable regular files and mocked platform utilities. Never pass a phone block device to the test harness.

Only the known HWFIG partitions listed in package.py are eligible as starting images. Extend that list after verification of a new baseline. Backup files stay on device in /data/adb/fig-kernel-backups/. Recovery and Android share the kernel. A successful write verification cannot guarantee the next boot.
