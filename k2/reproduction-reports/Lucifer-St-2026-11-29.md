# Windows 11 独立复现记录 · Lucifer-St · 2026-11-29

本次在全新检出的 `k2/` 中运行。七个锁定文件的两套校验和、四项静态审计及独立挑战声明的编译均已通过。本次仅完成部分复现。阶段 `build` 退出码为 1。

| 复现环境 | 本机记录 |
| --- | --- |
| 复现者 | @Lucifer-St（使用 Codex 执行并整理） |
| 验证日期 | 2026-11-29（美东） |
| 仓库提交 | `ce2f7538fd9ace0f85450c4cdc2d51c151e33685`，证明源码和构建配置无本地补丁 |
| 系统 | Windows 11 Enterprise x86-64，构建号 26300 |
| 硬件 | AMD Ryzen 9 9955HX，16 核 32 线程，系统可用物理内存总量约 31.2 GiB |
| 工具链 | Lean `4.36.0`，`x86_64-w64-windows-gnu`，提交 `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`；Lake `5.0.0-src+611c117`；Python `3.10.6` |
| 依赖与缓存 | Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`；从本机缓存复制九个依赖包，逐项比对 Git HEAD 与 `lake-manifest.json`。项目自身的 `.lake/build` 从空目录开始。 |

## 完整性和静态审计

Windows 检出时使用 `git -c core.autocrlf=false clone` 保留仓库换行。以下命令均从 `k2/` 执行。两个摘要工具来自 Git for Windows。

```text
md5sum -c verification/v2/CHECKSUMS.md5       exit 0, 7/7 OK
sha256sum -c verification/v2/CHECKSUMS.sha256  exit 0, 7/7 OK
python -B scripts/quick_verify.py              exit 0, 26.45 s
QUICK VERIFICATION SUMMARY: ALL 4 CHECKS PASSED.
```

核对覆盖挑战声明、公理检查文件、顶层主定理文件、工具链和 Lake 的三个配置文件，以及论文 PDF。审计脚本核对了 Python 数值实现、命名与猜想隔离、证书与 Lean 常量的一致性，并扫描了 6,959 个 Lean 文件。

## Lean 构建和核验

构建进程继承 `LEAN_NUM_THREADS=2`，Windows Job Object 对此次构建的进程树设置了 14 GiB 提交内存上限。表中时间为墙钟时间。

| 命令 | 结果 |
| --- | --- |
| `lake env lean --version` | 返回上述锁定版本 |
| `lake build Challenge` | 退出码 0，239.05 秒。Lake 报告 `Build completed successfully (7394 jobs).`，含已有的上游缓存任务。 |
| `lake build Challenge BuchstabSwitchingK2` | 退出码 1，55234.73 秒（仅续跑段；首次冷构建在完成 4,087 个项目模块后中断，保留缓存续跑） |
| `lake env lean AxiomsCheckK2.lean` | 未运行，前置步骤未完成 |
| `lake env leanchecker -v BuchstabSwitchingK2.AllEvenOnePlusTwo` | 未运行，前置步骤未完成 |
| 完整导出及可选外部检查器 | 未运行 |

在顶层冷构建期间，对刚从本仓库源码编译出的基础数学模块另外执行了 `lake env leanchecker -v BuchstabSwitchingK2.Core.MultiplicativeOmega`。输出为 `replaying BuchstabSwitchingK2.Core.MultiplicativeOmega`，退出码 0，耗时 31.96 秒（含 Lake 启动）。此检查覆盖素因子重数的基础引理。

`Challenge.lean:57:8: declaration uses 'sorry'` 来自独立挑战声明的预留位置。该声明的编译成功不能代替顶层证明的公理核对或独立内核回放。

**复跑时的一个细节。** 在本机的锁定版本上，`lake build -j 2 Challenge` 退出码为 1，原文为 `error: unknown short option '-j'`。上表使用未带 `-j` 的原始构建命令。线程环境变量和作业对象限额分开记录。

**证明范围。** 大于等于 `4 × 10^18` 的定理带有 Dirichlet L 函数的 GRH 前提。覆盖所有偶数的入口另带有限区间前提 `External.SmallEvenPremise`。本次复现记录不验证这两个前提本身。

## Windows 缓存与本机 Linux 补验

上表保留原 Windows 构建的结果。其后用单线程和相同的 14 GiB 作业限额续跑，仍以退出码 1 结束；主装配模块报告内存不足。

补验在同一台机器的 Linux 容器中进行。工具链仍为锁定的 Lean 4.36.0。对两个构建目标的本地导入闭包枚举出 6,754 个模块：保留 6,732 个现成的 Windows 编译对象，在单独目录中用原始源码逐模块补编余下 22 个（退出码均为 0）。容器只读访问项目源码和既有依赖，分片串行执行，使用内存上限与临时磁盘交换区。此项是混合平台补验。

顶层产物生成后，在该模块路径下运行原始 `AxiomsCheckK2.lean`，退出码为 0，解析并核对 265 个声明的公理列表。两条顶层主定理均只依赖 `propext`、`Classical.choice` 和 `Quot.sound`。独立挑战签名保留预期的 `sorryAx`。

`leanchecker -v BuchstabSwitchingK2.AllEvenOnePlusTwo` 输出 `replaying BuchstabSwitchingK2.AllEvenOnePlusTwo` 并以 0 退出。重新运行 `scripts/quick_verify.py`，四项均通过。完整导出和可选外部检查器未运行。
