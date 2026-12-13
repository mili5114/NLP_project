# C 代码面试速查与练习

依据课程评估PDF：个人code interview包括core implementation、trace reported results、behavior/failures及代码可读性；具体面试流程/时长仍待课程说明。下面是实际代码与数字，不承诺个人评分口径。

## 你需要能独立讲清的10个问题

1. **你具体实现了什么？** `src/evaluation/`的评分、读入、审计、汇总绑定和图表，相关CLI与回归测试；正式EVAL与分析展示。runtime由A、selective方法由B负责。
2. **23/27来自哪里？** `docs/evidence/eval_freeze_v1_20261130/per_task.csv`中过滤condition=C，success=True计数23；官方EVAL固定27任务。先核对audit与summary binding，不先挑成功记录。
3. **1.24%怎么算？** (11120.7407−10982.9259)/11120.7407≈1.239%，分母是D的平均输入token。每任务汇总所有调用，再对27任务平均；不是反馈字符降幅，也不是总GPU节省。
4. **无答案怎么判？** score.py加载私有reference，scoring.py按answer_type评分。无答案为失败；即使没有模型答案也先验证reference合法，不能掩盖NaN等坏数据。
5. **numeric和string？** 数值使用有限Decimal及课程1e-6容差，字符串strip后精确匹配。不是LLM评委。
6. **如何证明完整？** 官方EVAL任务集合×四条件=108唯一槽位；检查缺失/重复/split、code/model/config身份、turns字段和usage对账。
7. **为什么11个blocked可以合法？** blocked不是执行但消耗尝试；同块超过上限的事件必须blocked，之前执行效果保留。32次尝试后下一模型调用必须final-only，硬截止优先。
8. **为什么旧audit不能给新score背书？** aggregation.validate_binding比较输入指纹、slot、run/config身份和success类型。路径映射不改变答案/token等绑定字段；来源三文件hash另存。
9. **为什么C没赢D还算研究？** 公平消融显示85.19%对88.89%，输入仅少1.24%；负面结果也有效。不能用EVAL重新选阈值或删掉退步任务。
10. **最重要的失败？** grand_tour_vacation：第1轮C删event4，之后酒店参数/预算计算分叉；C错D对。轨迹展示行为，不能把相关性当唯一因果机制。

## 亲手练一次

```powershell
python -m unittest discover -s tests -p test_scoring.py
python -m unittest discover -s tests -p test_tool_audit.py
python -m unittest discover -s tests -p test_aggregation.py
```

打开下列文件并找到实际函数，不要背文件名：scoring.score_episode；tool_audit.audit_tool_attempts；aggregation.validate_binding。把23/27的CSV计数和1.24%的计算自己做一次。实际字段success为布尔/CSV True，不把condition C与成员C混淆。

## 局限的准确说法

145项CPU测试不是145次真实GPU实验；本批string_length真实路径已有，180秒截断未触发。扫描在线日志无reference不证明硬沙箱。88个锁包一致来自WorkBuddy报告，完整环境日志未全部提交，不能谎称个人已逐项核验。完整贡献见docs/contributions/C.md。
