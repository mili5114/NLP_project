# Project 14 正式 EVAL 运行说明

## 冻结候选

- 状态：待 A/B/C 核对。团队确认后再启动正式 EVAL。
- 运行代码：`a02fdd9bd122238ad925e93c03135d3eaf9c26ba`。
- 上游：`d607f56c9cfe9e8632ebaf65dcaf2b4b7fe1c6f8`。
- 环境：校内 HPC 二期，单张 NVIDIA A40，课程固定 PyTorch 和 Transformers 依赖。运行前核对环境锁和模型文件。
- 模型：`Qwen/Qwen3.5-4B`，模型和 tokenizer revision 为 `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`。BF16、greedy、关闭 thinking。
- 条件 A/B 使用课程配置。条件 C/D 共用 `configs/conditions/C2.json`，阈值 24。C 开启筛选，D 关闭筛选。
- 附件哈希、任务清单和运行预算见 `configs/frozen/freeze_manifest.json`。离线审计用 `configs/frozen/condition_config_shas.json`。
- A/B 的日志配置哈希为课程 runtime 文件的 SHA-256。C/D 的日志配置哈希覆盖条件、课程 runtime 哈希和方法参数，因此两者的日志哈希不同。
- DEV：C1/C2/C3 均为 14/16。C2 和 C3 平均输入 tokens 并列最低，按预定规则取编号较小的 C2。C2 与 D 同对 14 题、同错 2 题，平均输入 tokens 分别为 10318.00 和 10574.875。
- GPU 资源记录见 `configs/frozen/dev_gpu_ledger.psv`。DEV 使用现有参考 PyTorch 实现，正式批次统一使用同一套依赖和测量口径。

## 启动四条件正式评测

团队确认冻结包后，在独立、干净的运行目录中检出上述运行提交并初始化固定上游。冻结文档可从 PR 单独读取。作业日志中的 `code_commit` 按实际运行目录的 HEAD 记录。

在该运行目录执行：

```bash
git rev-parse HEAD
git -C third_party/code-act rev-parse HEAD
git status --short

mkdir -p logs
eval_root="runs/eval/eval_freeze_v1_$(date +%Y%m%d_%H%M%S)"

for cond in A B C D; do
    method_config=""
    case "$cond" in
        C|D) method_config="configs/conditions/C2.json" ;;
    esac

    COND="$cond" METHOD_CONFIG="$method_config" \
    SPLIT=EVAL TASKS="" LIMIT=0 RUNS_ROOT="$eval_root" \
    sbatch --job-name="c-codeact-eval-${cond}" \
      --partition=i64m1tga40u --gres=gpu:a40:1 \
      --time=02:00:00 scripts/env/gpu_job.sbatch || break
done

printf 'EVAL output root: %s\n' "$eval_root"
```

记录作业号和输出根目录。四条件共 108 个任务槽位，保留答错、无答案和超时记录。作业结束后，按 C 的执行手册检查日志、核对配置哈希并离线评分。正式数据用于最终评估，阈值保持 24。
