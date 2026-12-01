# 个人贡献记录 — 成员 C（郑启丹 QidanZheng）

分支：`c/evaluation-tools`（从 `origin/main` 创建，未合并默认分支）。

## 1. 本轮实际完成的代码

| 文件 | 内容 |
|---|---|
| `src/evaluation/scoring.py` | `score_episode`：Decimal 数值评分、字符串 strip 后精确匹配、无答案失败、参考数据决定 answer_type、数据错误明确抛出 |
| `src/evaluation/io.py` | 参考文件/episode/JSONL 索引/目录读取，synthetic 门控，确定性 JSONL 写出 |
| `src/evaluation/errors.py` | 数据错误与输入错误异常层次 |
| `src/evaluation/turns_reader.py` | turns.jsonl 独立读取适配层；合成最小 schema 文档化，不冒充 A 的最终字段 |
| `src/evaluation/audit.py` | 从官方 manifest 读任务名单；槽位完整性、轨迹/token/最终调用核验、synthetic 污染、hash 一致、课程预算检查 |
| `src/evaluation/aggregation.py` | 逐任务表、条件主表、C vs B / C vs D 配对；缺失 usage 不填 0，不完整数据标 INCOMPLETE |
| `src/evaluation/plots.py` | 成功率、token 成本、配对结局图；PNG/PDF，标题和图中标注合成 |
| `scripts/score.py` / `audit_results.py` / `summarize.py` / `plot_results.py` | 四个 CLI，仓库根目录直接运行，无需设置 PYTHONPATH |
| `scripts/make_synthetic_fixtures.py` | 可重复生成的 12 槽位合成数据与轨迹 |
| `tests/test_scoring.py` / `test_audit.py` / `test_aggregation.py` | 56 个单元测试 |
| `docs/C_evaluation_usage.md` / `C_handoff.md` / `C_eval_readiness.md` / `contributions/C.md` | 使用、交接、就绪度与个人贡献文档 |
| `.gitignore` / `requirements-evaluation.txt` | 忽略环境与原始日志；仅图表依赖 matplotlib |

## 2. 关键决策

- 数值比较全程 `Decimal`，按操作数指数动态提高精度，避免默认 28 位精度在高精度/大数边界误判；不经过 float。
- 参考里的 NaN/Infinity/未知类型是数据错误；预测里的同类问题是保留的失败样本，二者严格区分。
- 「有记录但模型失败」与「记录缺失」分列；缺失不会缩小成功率分母，审计失败仍写报告并非零退出。
- tokens 先按任务汇总全部调用再对任务求均值；缺失 usage 从该项均值中排除，不补 0。
- `C vs D` 才是筛选归因；`C vs B` 同时改变排序与筛选，报告中明确写清不能全部归因于筛选。
- 合成数据默认拒绝，只能显式 `--allow-synthetic` 使用；合成任务用独立清单，不写入官方 manifest；所有产物带合成横幅。
- 汇总不盲信 audit JSON：用输入指纹、唯一槽位集合、run/config 身份把评分文件重新绑定到审计；旧审计配新数据判 INCOMPLETE。
- 最终 Answer 与 final-only 轮是两个概念：交互轮产出 Answer 仍按 384 上限，只有预算后追加的 final-only 轮用 128 上限。
- 正式审计强制 version/config 检查：缺 code commit、model revision 或每条件 config hash 即不通过；config hash 按条件核对，不要求四条件相同。
- 参考值在无答案提前返回之前校验，避免把数据错误伪装成模型答错。
- 只实现 C 的离线工具，没有重建 runner、没有实现反馈条件、没有替 A/B 跑 DEV、没有下载模型或运行正式 EVAL。

## 3. 实际运行的验证

```bash
python -m unittest discover -s tests -v          # Ran 56 tests ... OK
python scripts/make_synthetic_fixtures.py        # wrote 12 synthetic episodes + trajectories
python scripts/score.py --episodes fixtures/episode.synthetic.json \
  --references fixtures/reference.synthetic.json \
  --out results/synthetic/scored.jsonl --allow-synthetic
# scored=1 success=1 synthetic=True
python scripts/score.py --episodes fixtures/evaluation/index.jsonl \
  --references fixtures/evaluation/reference.json \
  --out results/synthetic/scored_all.jsonl --allow-synthetic
# scored=12 success=6 synthetic=True
python scripts/audit_results.py --episodes fixtures/evaluation/index.jsonl \
  --split SYNTHETIC --conditions A B C D --allow-synthetic \
  --synthetic-tasks fixtures/evaluation/tasks.json \
  --condition-config-sha-file fixtures/evaluation/condition_config_shas.json \
  --out results/synthetic/audit.json
# audit status=PASS expected=12 recorded=12 errors=0 warnings=0 synthetic=True
python scripts/summarize.py --scored results/synthetic/scored_all.jsonl \
  --audit results/synthetic/audit.json --split SYNTHETIC --conditions A B C D \
  --allow-synthetic --synthetic-tasks fixtures/evaluation/tasks.json \
  --out-dir results/synthetic
# A:2/3 B:1/3 C:2/3 D:1/3；C 平均 input=126.6667 / output=10.3333；effective_complete=True
python scripts/plot_results.py --summary results/synthetic/summary.json \
  --out-dir results/synthetic/plots --allow-synthetic   # 6 个图表文件
```

正式模式（不加 `--allow-synthetic`）对同一合成输入返回退出码 2，确认门控生效。旧审计配新数据时 `summarize.py` 返回 2、状态 INCOMPLETE、`binding.problems` 含 `audit_fingerprint_mismatch`。

## 4. Review 后修复（第二轮）

| 问题 | 复现/回归测试 | 修复 |
|---|---|---|
| 汇总盲信 audit.complete | `BindingTests.test_stale_audit_with_new_data_is_incomplete`、`test_audit_without_fingerprint_is_incomplete`、`test_non_boolean_success_is_incomplete`、`test_duplicate_slot_cannot_exceed_100_percent`、`test_run_identity_mismatch_detected`、`test_config_identity_mismatch_detected` | `validate_binding` 用输入指纹、槽位集合、run/config 身份重绑定；重查重复/缺失/split/conditions/布尔 success；去重并把成功率封顶 1.0 |
| 最终 Answer 与 final-only 轮混淆 | `FinalAnswerSemanticsTests` 6 项、`TurnsReaderTests.test_usage_separates_the_two_final_concepts`、`test_final_only_turn_is_distinct` | 拆成 `produced_final_answer`（384 上限）与 `is_final_answer_turn`（128 上限、最后一行、无工具）；分别记录 |
| 正式版本检查可被跳过 | `FormalVersionTests` 3 项、`AuditTests.test_per_condition_hashes_may_differ`、`test_config_hash_mismatch_detected` | 正式审计强制 code commit/model revision/config hash；缺字段记错误；config hash 按 condition 核对，允许四条件不同 |
| 无答案时不校验参考值 | `NumericScoringTests.test_no_answer_still_validates_reference` | 参考值类型校验移到 null 提前返回之前 |

旧代码复现（issue 4）：在上一提交 `8c34964` 的 `scoring.py` 上，`score_episode({"final_answer": None}, reference="NaN", answer_type="numeric")` 返回 `success=False, no_answer` 而不报错；修复后抛 `DataError`。

## 5. 本轮边界

所有 `results/synthetic/` 下的表格与图都是合成演示，**不是实验结果**。正式 EVAL 尚缺 A 的平台/真实日志/参考导出与 B 的冻结包，详见 `docs/C_eval_readiness.md`。本轮未开展真实推理、未修改方法、未编造结果。

## 6. 2026-11-23：真实 DEV 对接

- 已同步 main 38198ea，新增 runtime_adapter.py 和 prepare_runtime_records.py，仅对派生副本做字段映射与结构核验。
- 32 条真实 DEV A/B 已读取；排除登记的旧 pilot；验证唯一槽位、逐轮 tokens/调用数与首个答案出口。原始文件未修改。
- 新增 9 个适配/输入保护测试，连同原 C 的56项共65项通过。
- 检出课程要求的提示签名尚未修正及两个预留最终轮出口待确认问题；详见 docs/C_REAL_LOG_REVIEW_20261123.md。未把结构检查当正式审计 PASS，未评分正确率，未读取 EVAL 轨迹，未运行模型。
- A 已有真实平台/日志；当前待交接重点变为修复后的协议一致数据和私有 reference 导出，B 的冻结包仍待交付。此前“没有真实日志”的状态已过时。

## 7. 2026-11-24：blocked 审计修正与 A 修复复查

已同步 A 的 beacbfc，确认提示签名与预留最终轮代码修复，但尚无对应新日志。新增 tool_audit.py，按顺序验证实际执行与 blocked，修正把超额 blocked 本身判为违规的误报，接入 audit.py/preparation 并核验 episode 计数。C 的76项测试通过。旧32条 DEV 的282次尝试=276执行+6 blocked，计数一致；只作旧数据诊断，不是正式认证。详见 docs/C_FOLLOWUP_20261124.md。

## 8. 2026-11-24：4条新样例验收

同步816fb14；新增显式DEV子集核验与任务wall超限提示，79项C测试通过。4条新样例结构一致，旅行A/B验证三参数find_flights。两条预算任务转为约237/255秒task_timeout，未到最终轮验证点；发现manifest团队SHA暂不可从GitHub解析。证据和交接见 docs/C_FIX_SAMPLE_REVIEW_20261124.md。未运行GPU、未修改A模块、未评分正确性。


## 2026-11-25：DEV v4 独立验收

详见 [C DEV v4 验收](../C_DEV_V4_REVIEW_20261125.md)。32/32 结构及评分复现通过，但 1 槽位工具预算耗尽后继续交互；新增转换审计与 6 项回归，当前 132 tests 通过。v4 结论为 INCOMPLETE，仅作诊断，等待 A 修复运行时、B 对齐协议后冻结。参考原文留本机，未跑新 GPU/EVAL。


## 2026-11-25：正式实验与展示准备

新增 C_EVAL_EXECUTION 执行/验收手册、结果章节骨架、C_POSTER_DEMO_PLAN 内容底稿、C_CODE_WALKTHROUGH 代码讲解材料。核对已有 CLI 与课程设置，保留 C/D 尚未接入、配置 hash 口径和 TA 展示形式待确认的边界。不启动 GPU/EVAL，不用 DEV 诊断结果填最终结果。

## 2026-11-25：A 工具预算修复独立验收

复核 de5b037，新增 tests/test_tool_budget_handoff.py 两项 C 集成测试（32 attempts = 4 executed + 28 blocked；final-only Action 不执行），并用 C adapter/auditor交叉检查。全套 138 项 CPU 测试通过，撰写 C_TOOL_BUDGET_FIX_REVIEW_20261125.md，放行新版 DEV，明确旧数据结论和 GPU 证据边界。

## 2026-11-26：DEV v5 独立数据验收

独立重跑正式记录审计、离线评分、绑定汇总、结构/预算/配置检查及 138 项 CPU 测试；核验真实工具预算转换和最终轮禁工具。保存公开审计证据、汇总表、验证回执，生成本地图表，撰写 C_DEV_V5_REVIEW_20261126.md，明确 DEV 与正式 EVAL、真实覆盖与 CPU 证据边界。未执行 GPU / EVAL。

## 2026-11-27：B 方法初步交接核验

独立检查 PR #4 a02fdd9，隔离运行 B 方法/runner 与 C 测试共 145 项通过，补 6 个候选 × 条件 CPU 接入样例并经 C adapter / 工具审计，回放 v5 的 219 条反馈生成候选触发与可见变化统计。撰写 C_B_METHOD_REVIEW_20261127.md，保留验证脚本与回执。未改 B 实现，未替 B 选阈值，未运行 GPU/EVAL。

## 2026-11-29：冻结验收与正式 EVAL 启动准备

独立核验四候选/消融共64条 DEV，重跑审计、离线评分、绑定汇总；重建334条动作反馈并比对文本及元数据；确认固定运行代码、课程字节、C2方法和各条件 hash，以及候选选择规则。145项CPU测试通过，公开验收证据归档。准备隔离checkout、版本/模型预检、唯一输出目录和四条件提交回执的EVAL启动脚本（bash -n通过）。SSH主机身份校验未满足，未投GPU/EVAL，不把准备当作实际运行。

## 2026-11-30：正式EVAL独立验收、评分与结果分析

接手fa071d0的108槽位，未重新推理；以派生路径映射解决HPC绝对轨迹路径跨平台定位，保留原记录及三文件SHA256。独立审计PASS、评分88成功、绑定COMPLETE；重建619条反馈，核验版本/配置/预算/最终轮，145项CPU测试通过。交付正式主表、C-B/C-D配对表、6个有轨迹位置的案例、3类PNG/PDF图表和结果章节03_results。明确D比C高1题、token节省仅1.24%的取舍；标注资源/环境附件证据边界，不回调DEV阈值。

## 2026-11-30：Poster / demo / 个人讲解交付

以正式EVAL审计数据制作A1横版矢量poster PDF和可编辑生成代码，构建含真实工具事件、可见反馈与下一动作的六案例离线HTML回放、三页静态备份、英文讲稿/中文理解稿与C面试速查。补六案例的实际短摘录和非因果解释，新增类别成功率/工具调用/执行成本统计到结果章节。逐页视觉检查修复海报文本越界；浏览器检查六案例导航、末轮边界、桌面及390px视口，无JS错误或横向溢出。生成不含私有reference的便携交付包与SHA256清单。源实现复用PDF/浏览器库，不将他人runtime或方法实现记为本人贡献。

## 2026-11-30：完整报告协作整合

用户明确授权在原分工基础上一起完成报告整合。C据A原稿、B方法/冻结材料、C审计结果组装可编辑Markdown与8页PDF（6页正文+参考/附录）。保留各原作者责任，不改写个人贡献归属；核对一手引用、表格、页数与版面，标明环境/资源证据缺项，更新最终便携包。A/B仍需核对各自模块的最终表述。

## 2026-12-01：白板适配与通知核对

阅读三张教师参考海报，核对NeurIPS2015模板页面与课程通知，区分参考排版和课程硬性限制。制作小白板A2竖版独立排版/源码并渲染检查，明确A1仅适配大白板，更新交付说明和待确认项。不把海报模板自由当作demo回放许可。

## 2026-12-01：按用户反馈精简海报

两版海报改为图示优先：A1 PDF提取词数503→238，A2 332→157，均减少约53%。用C/D并排反馈示意代替段落，保留完整0基线成功率图、核心1.24%输入节省/少1题取舍和真实案例；A1保留输入token图。预算/环境细节继续放报告及demo。统一两版可编辑代码，重建PDF并渲染检查，修正坐标标签换行、图例与底边距，尺寸保持适配两类白板。
