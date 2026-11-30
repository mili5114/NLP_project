# C 展示讲稿与操作卡

本稿的2分钟/5分钟是排练版本，不是课程规定时长。展示方式、是否允许仅用保存轨迹/录屏仍以TA说明为准。网页已明确标为 recorded replay，不把回放说成现场推理。

## 打开与操作

双击 `report/demo/index.html`，无需联网、服务器、GPU或参考答案。默认是 grand_tour_vacation 的 C/D 第1轮。左右箭头/按钮逐轮推进；滑条跳转；下拉菜单切换6个案例。工具区显示实际返回，feedback区显示模型可见内容，最后一栏显示下一次模型动作。证据路径在每列底部。离线评分的correct标记是判分结果，不是模型自行声称成功。

## 两分钟英文核心稿

Our question is whether removing redundant execution feedback can improve a code-action agent. We keep the model, tasks, execution protocol and budgets fixed, and change feedback presentation.

Condition C shows Python output first and removes a successful tool-return trace only when the complete return text is already visible and at least 24 characters long. Condition D uses the same renderer without filtering. We selected threshold 24 on DEV before running EVAL.

These are saved trajectories from our frozen EVAL, not live inference. In this first turn, C and D make the same four flight calls. The last return is already visible in Python output, so C removes event four from the trace. Feedback shrinks from 992 to 768 characters. We can then step forward to inspect actual subsequent code, instead of assuming that shorter feedback is always better.

On this task, both conditions use seven model calls, but C is incorrect and D is correct. Across all 27 held-out tasks, A, B, C and D succeed on 19, 22, 23 and 24 tasks respectively. C uses 1.24 percent fewer input tokens than D, but loses one correct task. This is a small cost-quality trade-off, not evidence that filtering improves accuracy.

We retained every failure. All 108 slots passed our independent audit, and all 619 action feedbacks were reconstructed from their recorded inputs. Our conclusion is limited to one model, one seed and this fixed task subset.

## 五分钟扩展版：插入三段

1. 在首轮展开实际tool return与feedback，指出event4的return仍在Python输出里；不是把工具调用取消了，调用计费和状态效果仍保留。推进到第2、4、6轮，比较酒店参数、重试和预算计算。不要说“已证明筛选使其误读”，只说“观察到分叉，唯一因果机制未确认”。
2. 切换 leisure_and_business_combo，展示同样都成功但C多一次调用；再切换 last_minute_tokyo_trip，展示C少一次调用。说明逐条反馈变短不保证整个轨迹更省token。
3. 切换 total_price_of_selected_items_1，展示共同无答案和预算耗尽。回到总结果，解释失败仍在27分母，D胜一题不能在EVAL后偷换主方法。

## 中文理解稿

我负责的是离线评分、协议审计、正式EVAL、配对分析和展示。我的核心工作不是只画图：我检查任务槽位、版本、配置、每轮预算及评分绑定，并用原始事件重建反馈。DEV v4中我发现了“32次尝试后仍继续交互”的协议问题，推动修复后再验收新数据。

正式结果里，C对B成功数23比22，但D是24。C对D只省约1.24%输入token，所以结论必须是有取舍，不能包装成全面提升。27题里只有一个成败不一致的配对，证据规模也不足以夸大统计优势。

## 三人接话与分工

- A解释模型/执行平台、预算与工具记录；不把C的审计实现算给A。
- B解释重复反馈规则、三个DEV候选和冻结；不让C替B解释所有方法细节。
- C解释成功率与token怎么算、验收证据、配对退步案例和局限。

## 现场检查

提前打开HTML并试六案例；保留 `static_backup.pdf`、poster.pdf及PNG。浏览器缩放100%，不依赖外网字体或CDN。录屏如获允许，开头说清“已保存的正式轨迹回放”；本包没有伪造录像文件或现场GPU成功。
