<div align="center">

# 华为畅享 7S · FIG-AL10 内核

**Huawei Enjoy 7S (`HWFIG` / Kirin 659 `hi6250`) · Linux 4.9.148 · LeaOS 20 (Android 13) · BakaSU v1.0.0**

[![Latest Release](https://img.shields.io/github/v/release/1XBsbt/fig-al10-kernel?label=Latest&color=2ea44f)](https://github.com/1XBsbt/fig-al10-kernel/releases/latest)
[![Pre-release](https://img.shields.io/github/v/release/1XBsbt/fig-al10-kernel?include_prereleases&label=Testing&color=d97706)](https://github.com/1XBsbt/fig-al10-kernel/releases/tag/fig-v1c-rc1)
[![Build FIG-AL10 Kernel](https://github.com/1XBsbt/fig-al10-kernel/actions/workflows/build-kernel.yml/badge.svg)](https://github.com/1XBsbt/fig-al10-kernel/actions/workflows/build-kernel.yml)
[![Check BakaSU upstream](https://img.shields.io/github/actions/workflow/status/1XBsbt/fig-al10-kernel/check-bakasu.yml?label=BakaSU%20Watcher)](https://github.com/1XBsbt/fig-al10-kernel/actions/workflows/check-bakasu.yml)
[![License: GPL v2](https://img.shields.io/badge/License-GPL--2.0-blue.svg)](COPYING)

**[手机直接下载正式版 V1-B（AnyKernel3 ZIP）](https://github.com/1XBsbt/fig-al10-kernel/releases/download/fig-v1b-rc2/FIG-AL10-v1b-rc2-AnyKernel3.zip)** · [V1-C RC1 测试版（含 swapoff 加速）](https://github.com/1XBsbt/fig-al10-kernel/releases/tag/fig-v1c-rc1) · [历史稳定回退 V1-A.2](https://github.com/1XBsbt/fig-al10-kernel/releases/tag/fig-v1a.2) · [所有发布](https://github.com/1XBsbt/fig-al10-kernel/releases)

</div>

---

## 核心特性

- **BakaSU v1.0.0 内置支持**：Manual Hook 集成，内核与 ARM64 管理器版本码 `35341`（UAPI 7），面向非 GKI Linux 4.9。
- **F2FS 关机 / 重启修复**：回移上游 `FULLSYNC` 防自死锁补丁，并将后台 GC 休眠移出 `SB_FREEZE_WRITE`，解决重启时 `/data` 冻结等待约 50 秒的问题（实机自动重启等待降至 ~0.2 秒）。
- **麒麟 659 电池计量修正**：标准电量和电流属性按 `μAh` / `μA` 上报，独立暴露有符号 `raw_cc_uah`，并修正高电量拔电显示偏差（保留原厂内部 SOC、充放电与温控逻辑）。
- **可复现云端构建**：GitHub Actions 锁定工具链（Linaro GCC 4.9.4）、BakaSU 提交与内核配置，全链路 SHA-256 校验。
- **高安全 AnyKernel3 打包**：针对华为独立 `kernel` / `recovery_ramdisk` 分区定制，跳过解包重组，内置设备/分区白名单校验、刷前备份、刷后整分区回读与自动回滚机制。

---

## 版本总览

| 版本 | 状态 | BakaSU | 核心内容与验证进度 | 下载入口 |
| :--- | :--- | :--- | :--- | :--- |
| **V1-B** | `Latest`（当前正式版） | v1.0.0 (`35341` / UAPI 7) | 电池计量 + F2FS 修复 + BakaSU v1.0.0。完整 IMG 与 AnyKernel3 刷写链路均已实机验证通过（镜像沿用已验收的 `fig-v1b-rc2` 构建） | [AnyKernel3 ZIP](https://github.com/1XBsbt/fig-al10-kernel/releases/download/fig-v1b-rc2/FIG-AL10-v1b-rc2-AnyKernel3.zip) · [Release](https://github.com/1XBsbt/fig-al10-kernel/releases/tag/fig-v1b-rc2) |
| **V1-C RC1** | `Pre-release`（测试版） | v1.0.0 (`35341` / UAPI 7) | 在 V1-B 基础上新增主线 `swapoff` 线性化加速（`b56a2d8af914` + 7 项修复），已通过 AK3 实刷与 4 GiB zRAM 调容测试，日常观察中 | [AnyKernel3 ZIP](https://github.com/1XBsbt/fig-al10-kernel/releases/download/fig-v1c-rc1/FIG-AL10-v1c-rc1-AnyKernel3.zip) · [Release](https://github.com/1XBsbt/fig-al10-kernel/releases/tag/fig-v1c-rc1) |
| **V1-A.2** | `历史稳定基线` | `30701` / UAPI 6 | F2FS 自动重启 3/3 实机通过，不含电池计量改动，适合作为经典回退版本 | [Release](https://github.com/1XBsbt/fig-al10-kernel/releases/tag/fig-v1a.2) |
| **V1-B RC1** | `Pre-release` | `30701` / UAPI 6 | 首个电池计量候选版，保留用于对比与云端复现校验 | [Release](https://github.com/1XBsbt/fig-al10-kernel/releases/tag/fig-v1b-rc1) |

> [!NOTE]
> **适用机型与环境**：华为畅享 7S（`FIG-AL10`，设备代号 `HWFIG`，平台 `hi6250`），单槽位，独立 24 MiB（`25,165,824` 字节）`kernel` 分区（`/dev/block/mmcblk0p31`），系统为 LeaOS 20（Android 13）。

---

## 手机端安装（AnyKernel3）

> [!WARNING]
> 1. **仅限已知内核升级**：为防止误刷原厂或未知分区，AnyKernel3 脚本仅允许从本仓库已验收版本（`V1-A`、`V1-A.1 RC1`、`V1-A.2`、`V1-B RC1`）升级；遇到相同镜像会跳过写入，未知镜像会直接中止且不做任何写入。
> 2. **刷前备好独立恢复途径**：本机型普通 Recovery 与 Android 共用 `kernel` 分区（`mmcblk0p31`），更新前请确认具备独立恢复手段（如 Fastboot 原厂 VRL 恢复镜像）。

### 安装步骤

1. 从 Release 下载以 `AnyKernel3.zip` 结尾的附件并核对 SHA-256（保留压缩包原样；GitHub 自动生成的 `Source code` 为源码，不可刷入）。
2. 在正常启动的 Android 中打开已获 Root 的 [BakaSU 管理器 v1.0.0](https://github.com/Baka-SU/BakaSU/releases/tag/v1.0.0)，进入内核安装页选择该 `AnyKernel3.zip`。
3. 脚本会自动依次执行：
   - 核对设备代号、平台、单槽位状态、`PARTNAME=kernel` 映射、24 MiB 容量及完整镜像哈希；
   - 将当前内核完整备份并校验至 `/data/adb/fig-kernel-backups/<原哈希>.img`；
   - 写入新镜像、`sync`、`blockdev --flushbufs` 并整分区回读校验 SHA-256。
4. 提示 `Installation complete. Reboot manually.` 后手动重启手机。

<details>
<summary>如果写入校验失败且自动回滚失败（应急恢复命令）</summary>

请**保持手机开机且不要重启**，保持 ADB Root 连接，在电脑端核对并手动回刷刷前备份：

```sh
adb shell su -c 'ls -l /data/adb/fig-kernel-backups/'
# 将 <BACKUP_SHA256> 替换为对应的 64 位备份文件名
adb shell su -c '
  img="/data/adb/fig-kernel-backups/<BACKUP_SHA256>.img"
  dd if="$img" of=/dev/block/mmcblk0p31 bs=1048576 &&
  sync && /system/bin/blockdev --flushbufs /dev/block/mmcblk0p31 &&
  sha256sum /dev/block/mmcblk0p31 "$img"
'
```

确认输出的两个 SHA-256 完全一致后再重启。

</details>

---

## GitHub Actions 云端构建

进入 [Build FIG-AL10 Kernel](https://github.com/1XBsbt/fig-al10-kernel/actions/workflows/build-kernel.yml)，选择 `main` 分支，点击 **Run workflow** 并填写版本号：

| `version` 输入 | 执行流程 | 典型用途 |
| :--- | :--- | :--- |
| `v1b-rc2` | 从 Release 获取实机验收的 RC2 镜像，校验固化 SHA-256 后打包并测试 AnyKernel3 | 快速重新打包/验证 AK3（约 15 秒） |
| `v1b-rc1` | 检出固定 RC1 环境完整复编，逐字节比对原始分区 SHA-256 后打包 | 历史基线可复现性回归 |
| 新版本号（如 `v1b-rc3`） | 编译当前分支源码，封装 24 MiB 镜像，生成并离线测试 AnyKernel3 ZIP | 开发与发布新实验版本 |

- Actions 产物默认保留 7 天：`FIG-AK3-*` 为外层下载容器（解压一层得到可刷 ZIP 与 `.sha256`），新编译内核的完整产物另存为 `FIG-AL10-*`。
- 实机验收后单独发布 Release，并在下一轮更新前将新验收的 24 MiB 镜像哈希加入 [起始版本白名单](.fig-ci/ak3/package.py)。
- [Check BakaSU upstream](https://github.com/1XBsbt/fig-al10-kernel/actions/workflows/check-bakasu.yml) 每天北京时间 09:17 自动检查上游新正式版，发现更新时自动创建一个去重评估 Issue，由维护者人工评审后决定是否合入。

---

## 源码、依赖与致谢

- **内核基线**：[Abdelhay-Ali/android_kernel_huawei_hi6250_KernelSU](https://github.com/Abdelhay-Ali/android_kernel_huawei_hi6250_KernelSU) · [原内核说明](README) · [GPL-2.0 许可证](COPYING)
- **Root 方案**：[BakaSU v1.0.0 (`5a0e8dd6`)](https://github.com/Baka-SU/BakaSU/tree/5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac)，构建时从基础 bundle 与增量包恢复并核对 [输入清单](.fig-ci/inputs.sha256)
- **工具链**：Linaro GCC 4.9.4 (`gcc-linaro-4.9.4-2017.01-x86_64_aarch64-linux-gnu`)
- **刷机包框架**：[AnyKernel3 by osm0sis (`41f04bdb`)](https://github.com/osm0sis/AnyKernel3/tree/41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1) · [打包与测试说明](.fig-ci/ak3/README.md) · [AnyKernel3 许可证](.fig-ci/ak3/upstream/LICENSE)
