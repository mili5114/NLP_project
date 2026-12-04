# C 冻结候选验收与 EVAL 启动状态（2026-11-29）

## C 验收结论：通过

交接提交 00f4182，实际运行代码 a02fdd9bd122238ad925e93c03135d3eaf9c26ba；冻结 C2，阈值 24，D 共用 C2 配置并关闭筛选。C 将 B 交接合入自己的审计分支以便核验，不更改 B 的原始记录、方法实现或冻结清单，不合并 GitHub PR。

四批 DEV 共 64 个记录，分别独立审计 PASS（每批 16/16，0 error / 0 warning）。使用本地离线参考重新评分，逐条 success/scoring_reason 与交付结果一致；全部汇总 COMPLETE。组合源码全套 145 项 CPU 测试通过（5.484s）。

| 候选/消融 | 成功数 | 平均输入 token | 平均输出 token |
|---|---:|---:|---:|
| C1 / 12 | 14/16 | 10405.5 | 733.4375 |
| C2 / 24 | 14/16 | 10318.0 | 731.125 |
| C3 / 48 | 14/16 | 10318.0 | 731.125 |
| D / 24 | 14/16 | 10574.875 | 754.5625 |

C2/D 同对 14 题、同错 2 题；相对于 D 的平均输入 token 降幅 2.4291067%。既定规则为成功数最大、输入 token 最低、候选编号最小，因此 C2 被选中。DEV 结论不充当正式 EVAL 结果，不做准确率提升结论。

## 冻结与反馈核验

- freeze_manifest 的 27 个 EVAL task、课程限制、模型设置、上游与固定 Git blob 哈希逐项一致。
- 运行代码关键文件与 a02fdd9 内容一致；C2 文件字节 hash 与冻结清单一致。
- 独立重算四条件 config_sha，与 condition_config_shas.json 和每条候选实际配置一致；A/B 是课程设置 hash，C/D 包含条件与方法参数，不能误当全环境 hash。
- 逐动作重建 334 条反馈，文本与元数据均逐条匹配（85/83/83/83）；重建依据运行条件与真实阈值，未替换原记录。
- Windows checkout 经 Git 自动转换为 CRLF，本机文件字节 hash 不等于 Linux 运行 hash。核验使用固定提交的原始 Git blob，并在重建配置身份时使用已验证的 Linux 字节 hash，不通过改写真实记录消除差异。GPU 启动脚本对实际 Linux checkout 再做严格字节校验。
- 证据：docs/evidence/freeze_review_20261129/，含四批审计/汇总、verify.py 与验证回执。复现先从仓库根运行各批 score 到 results/freeze_c_review/<批次>/scored.jsonl，再执行 verify.py。

## EVAL 当前状态：尚未提交作业

冻结清单原 status=pending_team_review 保留；此文是 C 的独立验收记录，不伪称 A/B 已另行签署。用户本次已要求 C 核对后启动，C 已完成本地核验；远端运行仍需同一依赖和模型文件。

从本机尝试连接：课程主机名 hpc2login.hpc.hkust-gz.edu.cn DNS 解析失败；文档列出的校内 IP 10.120.18.63 可到达 SSH 握手，但当前用户没有该主机的已核验 ED25519 known_hosts 项，StrictHostKeyChecking 拒绝连接。没有关闭主机校验，没有发送密码，没有启动 EVAL。尚未进入认证，不能推断账号是否可用。

已准备 scripts/submit_frozen_eval.sh，并通过 bash -n 语法检查。它从现有 Git 仓库创建全新独立运行目录、检出 a02fdd9、初始化固定上游；提交前验证课程/C2 字节、包版本和模型文件 hash；A40 四条件各提交一作业，27×4=108 槽位，清空 TASKS/LIMIT，C/D 固定 C2。每批生成唯一目录、原始 jobs 日志和提交回执。提交中途失败会停止，已有作业不自动重投。未在 Slurm 上运行，不能声称作业提交或实际 GPU 环境校验已通过。

在已经登录、环境可用的 HPC 终端，在拉取此 C 分支的仓库根执行：

```bash
bash scripts/submit_frozen_eval.sh
```

输出中保留 run_dir、output 和四个作业号。若已有正式批次在运行，先对照作业号和输出目录，不能重复执行本脚本。任何失败/超时/无答案都保留，正式结果不能用于回头调阈值。
