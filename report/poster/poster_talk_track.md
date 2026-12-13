# Poster presentation notes

## 90-second English talk

Hi, our project asks a narrow question: can a CodeAct agent receive less repeated tool feedback without losing task success?

In this setting, an agent writes Python, calls tools, and then sees execution output. A successful tool return can appear twice: once in the Python output and again in an ordered trace. We test a conservative filter that removes only a sufficiently long return when the same text is already visible in the Python output.

We compare four feedback conditions. The key comparison is C versus D: both use the same Python-first format and limits; only C applies the filter. We selected the 24-character rule on 16 development tasks and froze it before evaluating 27 held-out tasks.

The main result is a trade-off. C used 10,983 mean input tokens per task, compared with 11,121 for D, a 1.24% reduction. But C solved 23 tasks and D solved 24. Their outcomes agreed on 26 of 27 tasks, with one task solved only by D. So the filter saved a small amount of context, but we did not establish an accuracy gain.

The category plots are descriptive: their sample sizes range from two to eleven tasks, so they should not be read as reliable category-level comparisons. Our takeaway is that removing repeated feedback can reduce input slightly, but preserving tool-result associations may matter. We need larger evaluations before recommending filtering as a general strategy.

## 中文理解提纲

1. **研究问题**：CodeAct agent 能否少看到重复工具反馈，同时不损失任务成功率？
2. **重复从哪里来**：工具返回可能同时出现在 Python 输出和按顺序记录的 tool trace 中。
3. **方法**：C 只过滤满足严格条件的长重复字符串；D 使用相同 Python-first 格式，但关闭过滤。
4. **公平比较**：C 与 D 的预算、模型、工具和展示格式相同，核心差别是是否过滤；24 字符阈值在 16 个 DEV 任务上确定并冻结，再测 27 个 EVAL 任务。
5. **主要结果**：C 平均每题少用约 1.24% 输入 token，但成功题数是 23/27，D 是 24/27。
6. **结论边界**：这是一个小幅成本与成功率的取舍，不能说过滤提高了准确率；类别样本数很小，分类图只作描述。

## Suggested pointing order

1. Point to the research question and explain where duplicate feedback appears.
2. Point to the five-step pipeline; emphasize that tool execution and task state are unchanged.
3. Point to the C/D matched ablation, then the two result cards. State the token saving and the one-task success difference together.
4. Point to the category plots and say their N values are small.
5. End with the takeaway: small input reduction, no established accuracy gain.

## Likely questions

**Did filtering improve accuracy?**  
No. On this fixed 27-task EVAL set, C solved 23 tasks and matched control D solved 24. We report a cost/quality trade-off and do not claim an accuracy improvement.

**Why is C versus D the main comparison?**  
They use the same Python-first renderer and limits, with filtering enabled only in C. A/B also change how feedback is organized, so those comparisons cannot isolate filtering by itself.

**Are the category differences meaningful?**  
They are descriptive only. The category Ns are 2, 5, 9, and 11, which are too small for strong category-level conclusions.

**Does the filter change tool execution?**  
No. It changes what feedback is shown to the model after execution. Tool calls and their state effects remain in the task trace.

**What is the contribution if the result is mixed?**  
The work provides a reproducible, audited comparison and a conservative, deterministic filtering rule. The evidence shows that a small token reduction does not automatically preserve success on every task.

## One-sentence fallback

We tested whether removing exact repeated tool returns saves context; it saved 1.24% mean input tokens, but the matched control solved one more task, so the result is a trade-off rather than a win.
