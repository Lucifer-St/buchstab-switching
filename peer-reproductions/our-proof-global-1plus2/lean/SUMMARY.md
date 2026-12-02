# Our-Proof (Shen–Li) 第2、3节 Lean 独立复现（2026-11-30，云容器）

- 仓库 Our-Proof/The-global-1-plus-2-Goldbach-conjecture @ d5de7d8279fa276736c7413eae9557bd59670378，目录 section-2-3-lean
- Lean 4.35.0 (eb6cafb7)，Mathlib 56a005855ea17e0b0958f73ec801ae140b0a1679（cache.mathlib.org 缓存，9031 文件）
- grh-lean lsernau/grh-lean @ 72fead102f663d5c7a407964a13dc0cf9d977207（仅无条件版需要）
- 依赖脚本：chen_theorem @11dcca8（sha256 校验通过）；zeta @4704234、PrimeNumberTheoremAnd @16a8986、LeanArchitect @9f3bb53、zeta-23 @cec57f9 —— codeload tar 包被代理拦截，改为 git 按同一固定提交拉取后用脚本自带 --source 参数导入（内容等价）
- 机器：4 核，15 GB 内存，Linux x86_64

## 结果
- `lake build ChenSections`：全部通过（375 个 ChenSections 模块 + 依赖），无错误；约 07:04 开始、07:31 完成（约 27 分钟，Mathlib 用缓存）
- `lake env lean AuditCore.lean`：「The core proofs use the explicit GRH input.」（核心证明未加载上游 RH / Dirichlet 临界线证明）
- `#print axioms`：
  - ChenSections.section_two_under_grh：[propext, Classical.choice, Quot.sound]
  - ChenSections.section_three_under_grh：[propext, Classical.choice, Quot.sound]
  - 无 sorryAx，无 Lean.ofReduceBool（即无 native_decide）；源码 grep 亦无 sorry/native_decide
- GRH 为显式 Prop 前提 `ChenSections.GeneralizedRiemannHypothesis`（Mathlib RiemannHypothesis + 本原 Dirichlet L 函数临界带零点 Re=1/2）

## 条件版全量检查（补充，2026-11-30 09:21–10:35）
- 全量公理审计：作者 `Audit.lean` 把 `import ChenSections.CheckedUpstream` 改为 `import ChenSections`，去掉两条无条件版 `#check`（`AuditConditional.lean`）。ChenSections 命名空间下 **2061 条**导出定理全部通过，公理只在 {propext, Classical.choice, Quot.sound} 内。作者的 2064 条多出的 3 条是 CheckedUpstream 中的 manuscript_grh、section_two、section_three。日志见 `axioms-conditional.log`。
- 内核重放：一次性运行 `leanchecker -v ChenSections` 会并行重放全部模块，在 15GB 内存下 OOM（即使设 LEAN_NUM_THREADS=2 也一样）。改为逐模块单进程运行（`kernel_seq.sh`），**374/374 个模块通过，0 失败**，用时 2907 s。根模块 ChenSections.lean 只有 import，没有声明，因此跳过。日志见 `kernel-seq.log`。

## GRH 前提与上游陈述的核对
- 上游 GRH 来源唯一：lakefile 和 manifest 只有 lsernau/grh-lean @72fead1（subDir `grh`）。`CheckedUpstream.lean` 只 `import Main`，该模块解析到 `grh/src/Main.lean`。三个依赖脚本都不提供 GRH 证明。
- `GRHStatementCheck.lean` → `grh-statement.log`：
  - riemann 字段类型 == Mathlib `RiemannHypothesis`：true
  - primitive_zero_on_line 字段类型与 `PrimitiveDirichletLZerosOnLine`（grh/src/Statements.lean，只 import Mathlib，Mathlib 版本相同）定义体：Expr 结构比较为 false，`Meta.isDefEq` 为 true
  - 把上游两条陈述当作假设，按 CheckedUpstream 的写法构造 `GeneralizedRiemannHypothesis`：通过类型检查
- `GRHDiff.lean` → `grh-diff.txt`（pp.all 全文 diff）：两边只差绑定变量名（q/χ/ρ 对 N/χ/s），以及实数字面量 2 的 `instOfNatAtLeastTwo` 证明子项（上游抽成 `RiemannZetaZerosOnLine._proof_1`，我们这边是内联项）。按证明无关性两者相等，所以陈述在该证明子项之外结构一致，但不是逐字节相同。
- 结论：无条件版 = 本次复现的条件版 + grh-lean 对同一陈述的证明。grh-lean 本身（约 1600 个文件）未在本次复现中重新编译。

## 未复现
- `ChenSections.CheckedUpstream` 的编译，即 grh-lean 的证明本身：2 小时构建上限内只编到约 730 个文件，用户决定不再继续。
