# 华为畅享 7S · FIG-AL10

Linux 4.9.148 · ARM64 · LeaOS 20 · BakaSU v1.0.0（35341 / UAPI 7）· Manual Hook

**[手机直接下载 RC2 AnyKernel3 ZIP](https://github.com/1XBsbt/fig-al10-kernel/releases/download/fig-v1b-rc2/FIG-AL10-v1b-rc2-AnyKernel3.zip)**　[RC2 说明与校验文件](https://github.com/1XBsbt/fig-al10-kernel/releases/tag/fig-v1b-rc2)　[稳定回退 V1-A.2](https://github.com/1XBsbt/fig-al10-kernel/releases/tag/fig-v1a.2)

## 手机安装

适用于已运行本仓库已知内核的 FIG-AL10，设备代号 HWFIG，平台 hi6250，单槽位，独立 24 MiB kernel 分区。RC2 保留了电池上报和 F2FS 重启修复。该版本的完整 IMG 已通过实机启动、Root 和电池上报检查。ZIP 已通过离线测试及设备上的部分只读检查，尚待实际安装验证。

1. 下载文件名以 AnyKernel3.zip 结束的附件，核对 SHA-256。保留压缩包原样。GitHub 自动生成的 Source code 是源码。
2. 在正常启动的 Android 下使用已获 Root 的 [BakaSU 管理器](https://github.com/Baka-SU/BakaSU/releases/tag/v1.0.0)，通过内核安装页选择 AnyKernel3 ZIP。
3. 相同镜像会跳过写入。允许更新的旧版包括 V1-A、V1-A.1 RC1、V1-A.2 和 V1-B RC1。脚本核对设备、分区映射、容量与完整哈希，备份旧镜像到 `/data/adb/fig-kernel-backups/`，写入后同步并回读整分区。
4. 校验通过后手动重启。写入校验失败会尝试恢复备份。若恢复失败，请保持设备开机并保留 ADB 连接。普通 Recovery 和 Android 共用 kernel，更新前请准备独立恢复途径。

## GitHub Actions

进入 [Build FIG-AL10 Kernel](https://github.com/1XBsbt/fig-al10-kernel/actions/workflows/build-kernel.yml)，选择 main，点击 Run workflow。

| 版本输入 | 操作 |
| --- | --- |
| v1b-rc2 | 从 Release 获取通过实机验收的原始镜像，按固化哈希验证后打包。首次发布前可从原始构建 50792455861 获取 |
| v1b-rc1 | 检出固定的 RC1 构建环境，复编并比对原始分区 SHA-256，随后打包 |
| 新版本号 | 编译当前源码、封装 24 MiB 镜像并生成 AnyKernel3 ZIP。例如 v1b-rc3 |

Actions 只生成构建产物，保留 7 天。FIG-AK3 是下载容器，解压一层后得到安装 ZIP 和校验值。新编译的内核另存为 FIG-AL10 产物。验收后单独发布 Release，并在下一轮更新前将已验收的完整镜像哈希加入 [起始版本列表](.fig-ci/ak3/package.py)。

## 源码与依赖

- [内核基线](https://github.com/Abdelhay-Ali/android_kernel_huawei_hi6250_KernelSU) · [原内核文档](README) · [内核许可证](COPYING)
- [BakaSU v1.0.0](https://github.com/Baka-SU/BakaSU/tree/5a0e8dd6cbfe62690d8060a3c3e98d35fe686eac) 由基础 Git bundle 和增量包在 Linux 恢复。工具链为 Linaro GCC 4.9.4，构建脚本校验 [输入清单](.fig-ci/inputs.sha256)。
- [AnyKernel3 by osm0sis](https://github.com/osm0sis/AnyKernel3/tree/41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1) · [打包与测试说明](.fig-ci/ak3/README.md) · [上游许可证](.fig-ci/ak3/upstream/LICENSE)
- [BakaSU 正式版检查](https://github.com/1XBsbt/fig-al10-kernel/actions/workflows/check-bakasu.yml) 每天北京时间 09:17 计划运行，发现新正式版后创建一次评估 Issue，合并与发布由维护者执行。
