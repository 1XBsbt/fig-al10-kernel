# 华为畅享 7S · FIG-AL10

Linux 4.9.148，ARM64，BakaSU 30701/6。内核基线为 `fig-v1b-rc1`（`6fffeb742`）。原内核说明见 [README](README)。

## 编译与下载

1. 打开 [Build FIG-AL10 Kernel](https://github.com/1XBsbt/fig-al10-kernel/actions/workflows/build-kernel.yml)，点 **Run workflow**，选择 `main` 或从 main 新建的开发分支。
2. 原版复编保留 `v1b-rc1`。修改过源码的构建填写新版本，例如 `v1b-rc2`。使用小写英文字母、数字、点和连字符，以字母或数字开始，最多 31 个字符，避免连续的点。
3. 等任务成功，在运行页面的 **Artifacts** 下载压缩包。保留期 7 天。失败任务可能保留诊断文件，仅供排查。
4. 解压后执行 `sha256sum -c SHA256SUMS.txt`。分区镜像为 24 MiB 的 `FIG-Kernel-版本号.img`，`Image.gz` 是镜像里的压缩内核。构建只生成文件，刷写和实测由本地单独操作。

## 复现依据

RC1 的实机镜像 SHA-256 为 `e4fccc4cffedace24b732b9e15cfb623a218bb574b4c22c771929b028aee582d`。工作流在 RC1 模式下逐次检查此值。脚本固定原版构建路径、时间、五个基带驱动的日期时间宏和公开 X.509 证书。其他版本使用提交时间作为内核构建时间，并由原有构建规则生成新证书。

[构建脚本](.fig-ci/build.sh) 使用 Ubuntu 22.04、Linaro GCC 4.9.4、两个华为 GCC 插件、BakaSU 提交 `963810b7` 和 [内核配置](.fig-ci/config)。这些依赖由 [SHA-256 清单](.fig-ci/inputs.sha256) 校验。BakaSU 恢复到内核目录旁的 `baka`，保留源码中的相对链接。[封装脚本](.fig-ci/pack.py) 使用已核对的 Android boot v0 字段生成镜像。

内核编译仅接受手动触发。原历史标签保留上游工作流，复编请选 main。

## 已验收版本与上游检查

[历史版本](https://github.com/1XBsbt/fig-al10-kernel/releases)中，V1-A.2 是正式回退基线，V1-B RC1 是电池计量候选版。历史标签的自动源码包按当时提交生成。复现环境和固定的 BakaSU 归档位于 main 的 .fig-ci 目录。

[检查 BakaSU](https://github.com/1XBsbt/fig-al10-kernel/actions/workflows/check-bakasu.yml) 计划每天北京时间 09:17 运行，也可在 main 手动触发。它读取构建脚本固定的提交，与 [BakaSU 最新正式版](https://github.com/Baka-SU/BakaSU/releases/latest) 比较。当前源码已包含该版时只写运行摘要。上游有新提交或历史分岔时，每个正式版创建一条 Issue，关闭后保持静默。预发布版和 main 的日常提交不触发提醒。源码升级、编译和发布由维护者单独执行。
