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

工作流仅接受手动触发。原历史标签保留上游工作流，复编请选 main。
