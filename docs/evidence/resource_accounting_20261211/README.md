# A 的原始资源与环境证据（2026-12-11）

Owner：A（SibeiLYU）。用途：补齐 `docs/gpu_ledger.md` 的原始依据，供 C 汇总项目总资源账目。以下文件均为只读采集，不改写实验数据。

## 文件与来源

| 文件 | 采集方式与来源 | 说明 |
|---|---|---|
| `sacct_20261211.psv` | mgmt-3 上 `module load slurm; sacct -S 2026-11-21 -u aiaa4051_038 -X -o JobID,JobName,Partition,Account,AllocCPUS,AllocNodes,Elapsed,Start,End,State,ExitCode,ReqTRES,AllocTRES,NodeList -p` | 58 条作业记录，`Elapsed` 合计 11026 s = 3.0628 GPU·h（每作业 1 卡）；含失败、预热、重复和取消未启动的作业。 |
| `env_verification_smoke_14051595.out` | HPC `~/codeact-work/runs/smoke/14051595.out` 原样复制 | 作业 14051595 的 GPU 冒烟输出：Python 3.10.22、六项固定版本全部 `[ok]`、`torch.cuda.is_available()`、模型类 `Qwen3_5ForConditionalGeneration`、贪心生成 `ready`、exit=0。 |
| `env_freeze_20261211.txt` | 登录节点 `conda activate codeact; python -m pip freeze` | 当前环境的原始依赖清单；头部含主机名与采集时间。 |
| `env_lock_comparison_20261211.txt` | 本地比较 `configs/locks/env-20261121-160506.txt` 与上面的实测清单 | 六项固定版本全部 OK；相比 11-21 锁文件新增 `flash-linear-attention==0.6.0`、`fla-core==0.6.0`、`einops==0.8.2`，无缺失。附完整 `diff -u`。 |

## 交叉核对

- `sacct` 原始 `Elapsed` 求和 = 3.0628 GPU·h，与 `docs/gpu_ledger.md` 的 3.06 GPU·h 一致。
- 日志中的开始/结束时间与 `docs/gpu_ledger.md` 明细一致（例如 14051595、14061564、14129030/31）。
- 速度基准作业 14061564 的解码速度结论（23.6–25.2 tok/s）记录在 `docs/gpu_ledger.md` 与报告设置章节；原始 `.out/.err` 仍在 HPC `~/codeact-work/logs/`，本证据目录收录的是环境冒烟输出，不是基准输出全文。

## 边界

- 这份 `sacct` 按 `-u aiaa4051_038` 导出，覆盖 A 提交的作业；C 的正式 EVAL 四作业（14210032–14210035，报告值合计 1.026 GPU·h）由 C 单独汇总，不重复计入这里的 3.0628。
- 排队时间不计入 GPU·h；取消且未启动的作业 `Elapsed=0`，保留在原始表中但不计卡时。
- 2026-11-22 之后新增的 FLA 内核只影响解码路径性能，不改变课程固定的六项依赖版本；本比较是实测证据，不替代 `configs/versions.json`。
