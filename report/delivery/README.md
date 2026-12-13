# C 最终交接入口（2026-11-30）

## 可以直接使用的成品

| 用途 | 文件 | 使用方式 |
|---|---|---|
| 完整报告审阅版 | report/final_report.pdf + final_report.md | 正文6页，参考/附录另2页；包含个人贡献声明；资源附件仍待补齐 |
| 海报PDF | report/poster.pdf | A1横版84.1×59.4cm，适配120×90cm大白板；模板不限 |
| 小白板海报 | report/poster/poster_A2_portrait.pdf | A2竖版42×59.4cm，适配56×86cm小白板 |
| 56×86 cm 海报（扩充版） | report/poster/poster_research_56x86_rev9.pdf | 竖版单页；突出 C/D 主数字，标明图表优劣方向与类别 N，使用高对比坐标轴及 C 青绿/D 深灰配色；加宽并展开案例卡片，配对统计与案例说明错开 |
| 扩充版海报预览 | report/poster/preview_research_56x86_rev9.png | 屏幕预览，打印请使用对应 PDF |
| 可编辑海报源 | report/poster/build_research_poster.py | 修改文本/尺寸/作者显示后重新导出；数据来自正式CSV |
| 真实轨迹demo | report/demo/index.html | 双击离线打开，无GPU、服务器、CDN或参考答案 |
| Demo源 | report/demo/template.html + build_demo.py | 修改模板后运行python report/demo/build_demo.py |
| 静态备份 | report/demo/static_backup.pdf | 无交互时展示摘要和配对证据 |
| 讲稿/操作卡 | report/demo/speaker_notes.md | 英文核心稿+中文理解稿，短/长排练版本 |
| 案例证据 | report/demo/case_analysis.md | 6个案例，含工具返回/反馈/后续动作短摘录和原始路径 |
| C面试准备 | report/demo/C_interview_notes.md | 真实数字追溯、代码解释与练习 |
| 正式结果章节 | report/sections/03_results.md | B整合至六页以内正文报告 |
| 图表与源表 | report/figures/eval_freeze_v1/；docs/evidence/eval_freeze_v1_20261130/ | PNG/PDF、每任务/配对/类别结果 |

## 已检查

Poster已渲染并视觉检查，修正文本越界；当前扩充版为56×86 cm竖版单页。Demo六案例、前后切换、末轮边界、390px窄屏和浏览器JS错误检查通过。没有内嵌私有reference；所有展示来自已公开的正式轨迹和独立评分标记。Demo明确标注recorded replay，不是现场推理。

2026-12-10：最新扩充版海报为 report/poster/poster_research_56x86_rev9.pdf，已重新生成、视觉检查并确认 PDF 为 56×86 cm 单页。结果区先呈现冻结 A/B/C/D 的 C/D 成功率与输入 token 权衡，再展示完整条件柱点图、分类结果和配对轨迹；底部 Takeaway 已放大。已补充 higher/lower is better、类别 N 与小样本提示，统一 C 青绿/D 深灰配色并加深坐标轴。另附 poster_talk_track.md 讲稿。E 后续实验仍在运行，尚未纳入本版海报。结果仅来自已冻结且已审计的 108 条记录。

## 团队仍需完成的收尾

- 按用户要求，C已先完成整合报告PDF与Markdown源稿：report/final_report.pdf、report/final_report.md。正文6页、参考文献1页、附录1页。A/B核对设置/方法表述及贡献，三人统一审阅即可，不需B再从零组装。
- 海报作者为课程登记姓名；三位成员的学号与个人贡献声明已写入报告 Appendix C。海报模板不限、两类白板尺寸已明确，选用版式见docs/COURSE_FORMAT_UPDATE_20261201.md；展示时长、是否允许仅回放/录屏仍待TA说明；本包没有未经实录的视频。
- WorkBuddy补存已有GPU验证/环境锁比较原始日志，以及sacct导出（含所有开发/失败/预热成本）；不重新跑来补好看数字。
- 正式作业报告时长合计3692秒=1.026单卡GPU小时，只是正式四作业小计。不是整项目GPU预算账目。
- 最终提交人核对课程平台所需格式、截止日期；不要把本文件当已经上传课程系统。GitHub PR合并也尚需团队实际执行。

## 结论统一口径

A/B/C/D成功19/22/23/24。C相对B输入token低1.53%，相对D低1.24%，但比D少成功1题。DEV选定C2不因EVAL中D更高而改选。主张可复现的公平比较和观察到的质量/成本取舍，不宣称全面提升。

## 重建和便携包

海报/静态备份构建需要Python reportlab（本次使用Codex bundled Python），demo构建只需要标准库和完整仓库原始轨迹。便携包C_delivery_20261130.zip包含已生成的PDF/HTML/讲稿和公开证据；解压后直接打开report/demo/index.html即可回放。源文件重建仍需完整仓库。包由scripts/build_C_delivery.py生成，公开文件hash在manifest.json中；zip本身不作为唯一原始证据。

## 2026-12-01：海报精简版

两版均改为图示优先：A1文字约503→238词、A2约332→157词（PDF提取词数）。正文只保留方法对照、成功率图、输入成本/消融和一个真实案例，细节放报告与demo。印刷尺寸不变，正式结果和局限不变。A1保留输入token柱图；A2进一步聚焦C/D取舍。

## 2026-12-01: Overleaf and balanced poster revision

Project: https://www.overleaf.com/project/6b0e8cfcd14fc97b31b0eea1 . report/final_report.pdf is the online-compiled PDF: six body pages, one reference page, one appendix page. The earlier review layout is archived as final_report_review_layout.pdf. The official 2015 style is unchanged.

Current posters restore the question, method, common setup and conclusion: approximately 282 words (A1), 194 words (A2). The earlier 238/157-word figures describe the previous sparse revision. Dimensions, frozen methods and results are unchanged. The newest research-density 56×86 cm version is `report/poster/poster_research_56x86_rev9.pdf`.

## 2026-12-12: E/D full DEV supplement

Appendix D in `report/final_report.pdf` summarizes the completed 16-task-per-condition E/D DEV follow-up and shows paired outcomes plus per-task input-token savings. The audit was reported PASS for 32/32 slots, but the pre-registered gate did not pass: E saved 0.99927%, below the required 1% by 0.065 token/task. The original A/B/C/D results remain unchanged. The separate post-hoc E/D EVAL jobs 14470627/14470628 were reported pending; results, if completed, must remain exploratory and separate. See `docs/TEAM_UPDATE_20261212.md` and `docs/evidence/followup_dev_20261210/README.md`; the canonical raw DEV server batch still needs syncing into the repository.
