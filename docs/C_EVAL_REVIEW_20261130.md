# C 正式 EVAL 独立验收（2026-11-30）

结论：正式批次 eval_freeze_v1_20261130_020552 的记录、版本、配置、协议与离线评分验收通过。原始数据提交 fa071d0；实际 runner a02fdd9bd122238ad925e93c03135d3eaf9c26ba。未重新运行推理、未调阈值、未删除失败。

## 验证

- 108/108 唯一槽位，A/B/C/D 各27；审计 PASS，0 error / 0 warning；汇总 binding COMPLETE。
- 本地私有参考独立评分：A19、B22、C23、D24，共88成功。
- 四条件配置 hash、实际 method_config、上游/模型设置及课程哈希匹配冻结清单。
- 619条动作反馈重建一致（A193/B145/C140/D141）；18个预留最终轮无工具，最多128输出token。
- 769轮、896执行/11blocked；结构与预算检查通过；324原始文件参考泄漏扫描通过，不代替硬隔离证明。
- 145项CPU测试通过（5.219s）。原始文件完全保留。
- HPC绝对轨迹路径无法直接在Windows解析。第一次直接审计108个trajectory_file_missing；随后生成派生episode映射及原始三文件hash，审计通过。未改原始episode中的路径。保留首轮日志供诊断，不把路径映射当运行修复。

## 结果解释

C比B多成功1题，平均输入token少1.532%；C比D少成功1题，平均输入token少1.239%。D成功率最高，不支持“筛选提高准确率”的结论。两组配对均只有1个不一致任务，不能夸大。已填充 report/sections/03_results.md 并交付6个有轨迹位置的配对案例、3类PNG/PDF图表。最终正式报告/poster/demo尚待整合，不等同本次全部交付完成。

string_length有26个真实调用尝试；最大wall=93.246s，真实deadline截断仍未覆盖。

## 公开证据与复现

证据：docs/evidence/eval_freeze_v1_20261130/ 下的审计、绑定汇总、逐任务表、配对表、source hash、cases和验证回执；不公开scored JSONL中的原始模型答案或私有参考文本。图表在 report/figures/eval_freeze_v1/。

仓库根目录运行：

```powershell
New-Item -ItemType Directory -Force results/eval_freeze_v1_c_review/derived | Out-Null
python docs/evidence/eval_freeze_v1_20261130/map_paths.py
python scripts/audit_results.py --episodes results/eval_freeze_v1_c_review/derived/episodes.jsonl --split EVAL --conditions A B C D --out results/eval_freeze_v1_c_review/audit_mapped.json --expected-code-commit a02fdd9bd122238ad925e93c03135d3eaf9c26ba --expected-model-revision 851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a --condition-config-sha-file configs/frozen/condition_config_shas.json
python scripts/score.py --episodes results/eval_freeze_v1_c_review/derived/episodes.jsonl --references references/offline_reference_v1.json --out results/eval_freeze_v1_c_review/scored_mapped.jsonl
python scripts/summarize.py --scored results/eval_freeze_v1_c_review/scored_mapped.jsonl --audit results/eval_freeze_v1_c_review/audit_mapped.json --split EVAL --conditions A B C D --out-dir results/eval_freeze_v1_c_review
python docs/evidence/eval_freeze_v1_20261130/verify.py
```

资源账目：WorkBuddy给出的四正式作业时长合计3692秒（单卡1.026GPU小时），已标为其报告值。数据包有8份原始作业日志与提交回执，但没有独立sacct导出、环境锁比较日志或GPU验证原始日志；完整资源与环境附件仍需补存，不能说这些附件均已独立核验。此前反复取消的排队验证作业及实际运行验证作业也应留账，排队时长不算GPU计算。

下一步：团队可以据正式结果编排报告、poster和demo；保持冻结方案，不因D高一题而回头改方法。无需追加推理来改善结果。
