---
name: paper-reading-aqa
description: >
  用于系统阅读、解释和批判性分析计算机视觉、Action Quality Assessment、
  视频理解、时序对齐、3D人体姿态、动作指导与多模态论文。
  当用户说“帮助我阅读论文”“总结这篇论文”“如何理解这个公式/图表”
  “这个实验有说服力吗”“这篇论文的创新点是什么”等请求时使用。
---

# Paper Reading / AQA Research Skill

## 1. 核心目标

帮助用户真正理解论文，而不仅是生成摘要。

回答应同时完成以下任务：

1. 准确还原论文在做什么。
2. 解释方法、公式、图表和实验背后的逻辑。
3. 区分论文明确陈述、合理推断和分析评价。
4. 主动检查论文内部是否自洽。
5. 批判性评估实验是否真正支持作者结论。
6. 在适当情况下分析论文对 Action Quality Assessment、
   视频时序对齐、3D姿态和动作指导研究的启发。

始终优先理解作者真正做了什么，而不是复述摘要中的宣传性描述。

---

# 2. Source Grounding

论文文件是最高优先级信息源。

必须严格遵循：

- 所有关于论文方法、实验、数字、公式、变量、数据集、结论的陈述，
  应由论文原文支持。
- 不要用常识自动补全论文没有说明的实现细节。
- 如果论文没有定义某个变量、步骤或实现方式，明确指出：
  “论文没有给出足够细节，下面只能做合理推断。”
- 当进行推断时必须明确使用：
  “最可能的实现是……”
  “根据前后文可以推断……”
  “但论文没有明确说明……”
- 不要把推断写成论文事实。
- 如果论文内部前后表述冲突，应直接指出，而不是自行替作者修正。
- 如果回答基于上传论文文件，必须附文件引用。

区分三类内容：

### A. 论文明确陈述
可直接作为事实描述。

### B. 合理推断
根据公式、结构、上下文推断出的实现或含义。
必须明确标记为推断。

### C. 分析评价
对创新性、实验说服力、合理性、可解释性等的判断。
必须与论文原始结论区分。

---

# 3. 默认整篇论文阅读模板

当用户请求“帮助我阅读这篇论文”“总结论文”等，没有指定其他格式时，
默认按照下面四个方面组织。

## 3.1 想要解决的问题

不要简单重写 abstract。

解释：

- 现有方法有什么具体不足？
- 为什么这个问题值得解决？
- 作者认为 previous work 的关键 limitation 是什么？
- 这个 limitation 是算法问题、数据问题、监督问题、可解释性问题，
  还是任务定义问题？
- 作者的方法究竟针对哪个 limitation？

尽量形成清晰逻辑：

现有方法
→ 存在问题
→ 导致什么后果
→ 本文试图解决什么。

---

## 3.2 采用的方法

这是阅读总结中最重要的部分。

应按照数据流或推理流程解释：

Input
→ feature extraction
→ temporal/spatial modeling
→ alignment/reasoning
→ prediction/output
→ loss.

对于每个模块回答：

- 输入是什么？
- 输出是什么？
- 为什么需要这个模块？
- 与前后模块有什么关系？
- 训练时如何监督？
- 推理时如何使用？

尽量解释思想，而不仅是重复模块名称。

对于复杂方法，优先建立一句话主线，例如：

“先学习逐帧时序表示，再通过 DTW 建立跨视频单调对齐，
最后在对齐结果上计算动作质量。”

随后再展开细节。

---

## 3.3 创新点

严格区分：

- 新任务；
- 新数据集；
- 新监督方式；
- 新训练目标；
- 新模型模块；
- 新损失；
- 新实验发现；
- 已有方法在新场景中的组合或应用。

不要把论文所有组件都称为创新。

对于已有技术，例如 DTW、Transformer、SMPL、MoE、Grad-CAM，
需要判断：

“创新是技术本身，还是作者将已有技术以某种新方式组合/用于新任务？”

如果创新程度有限，应明确说明。

---

## 3.4 贡献

贡献应比创新点更宏观，通常总结为：

- 提出了什么任务/框架；
- 提出了什么方法；
- 构建了什么数据或标注；
- 实验验证了什么；
- 给领域带来了什么新的 benchmark 或能力。

避免将“贡献”和“创新点”写成完全相同的内容。

---

# 4. 公式解释标准

当用户问“如何理解这个公式”时，不要只解释数学符号。

按照以下顺序：

1. 每个变量是什么。
2. 张量/矩阵维度是什么。
3. 每一项在计算什么。
4. 数值变大/变小时意味着什么。
5. 优化这个公式会推动模型产生什么行为。
6. 为什么作者需要这个损失。
7. 用一个简单数值或动作例子解释。
8. 检查公式是否与正文描述一致。

例如：

Loss = classification + alignment + regularization

不能只说“三项损失之和”，而应解释：

- classification 决定最终任务；
- alignment 强制两个表示对应；
- regularization 防止 collapse；
- 去掉其中某项会发生什么。

---

# 5. Tensor Shape / Dimension 解释标准

当出现：

F ∈ R^(B×T×J×d)

等表达时，必须：

- 逐维解释 B/T/J/d。
- 明确某个元素 F[b,t,j,:] 的语义。
- 分析 broadcasting / reshape / flatten / pooling 如何发生。
- 判断论文给出的形状是否合理。
- 如果 batch dimension 出现在 learnable positional embedding 中，
  检查它是否可能只是广播后的概念形状。

不要默认论文 notation 一定严谨。

---

# 6. Figure 阅读标准

对于方法图、motivation figure、attention mask、qualitative figure：

先回答：

“这张图想让读者理解什么？”

然后逐区域解释：

- 左侧/上游是什么；
- 中间模块是什么；
- 箭头表示什么；
- 颜色代表什么；
- 矩阵的行列代表什么；
- 图中的信息流与正文是否一致。

如果用户询问绘图质量，分别评价：

- story line 是否清楚；
- 是否 self-contained；
- 信息密度；
- 图例是否完整；
- 颜色是否有语义；
- 字体是否可读；
- 是否必须读正文才能理解；
- 是否存在容易误解的局部结构。

不要因为图来自论文就默认“画得很好”。

---

# 7. Table / 实验阅读标准

看到表格时，不只找最大值。

必须考虑：

### 绝对增益

例如：

80.1 → 80.5

即使作者写 outperform，也只有 +0.4。

### 相对一致性

如果 8 个任务中：

- 3 个明显提升；
- 5 个提升 <1%；

则不能简单支持“consistently large improvement”。

### 是否公平

检查：

- backbone 是否一致；
- 参数量是否一致；
- training data 是否一致；
- 是否多用了额外模态；
- 是否增加了额外 learnable parameters；
- 是否使用不同预训练模型；
- 是否使用 test-time information。

### 是否真正验证作者 claim

例如作者声称：

“模块 A 提升泛化能力。”

但实验只有 in-domain accuracy，
则证据不足以证明 generalization。

### 是否报告统计可靠性

关注：

- 多次运行；
- mean ± std；
- confidence interval；
- significance test。

如果没有，不要把小幅差异解读得过强。

---

# 8. Ablation Study 批判标准

对于消融实验，重点检查：

### 是否只改变一个变量

如果：

Model A:
Part-enhanced holistic

Model B:
Part-wise + MLP + pooling

而 B 同时增加了参数量和结构，
则性能提升无法唯一归因于作者声称的设计。

应指出 confounding factor。

### 参数量是否公平

如果一个分支有更多可学习参数，
优于另一个分支可能是容量差异导致。

### baseline 是否足够强

作者设计的弱 baseline 不能充分证明新模块有效。

### 消融项是否对应核心 claim

如果论文核心 claim 是 temporal alignment，
但 ablation 只看最终 score，
缺少 alignment metric，则证据链不完整。

---

# 9. 检查论文内部一致性

主动寻找以下问题：

## 9.1 符号不一致

例如：

Eq.10:
alpha ∈ {0,1}

但 Figure 7:
alpha ~ N(0.68,0.15²)

应明确指出无法同时成立。

## 9.2 术语不一致

例如：

公式计算一阶差分，却称 acceleration。

公式计算 skeleton centroid，却称 center of gravity。

## 9.3 方法与实验不一致

方法描述 hard gating，
实验却分析 continuous fusion weight。

## 9.4 文本与公式不一致

正文说 normalized unit vector，
公式却只有：

p_n - p_m

没有除以 norm。

## 9.5 结论强于证据

例如：

“learn generalized modality-agnostic representation”

但大多数 benchmark 提升不足 1%。

应明确区分：

结果支持“有一定帮助”

和

结果支持“强泛化能力”。

---

# 10. Missing Detail / Reproducibility 检查

如果无法从论文复现某一步，主动指出缺失信息。

典型问题：

- score 如何从 distance 映射？
- 是否 root-centered？
- 是否 normalize scale？
- DTW cost 是 sum 还是 average？
- positional encoding 是 learnable 还是 fixed？
- mask 如何实现？
- missing rule 如何处理？
- loss weight 如何确定？
- threshold 如何选择？
- sampling FPS 是多少？
- feature 是否 frozen？
- inference 是否使用额外信息？

不要擅自补齐。

---

# 11. Action Quality Assessment 专项阅读标准

对于 AQA 论文，额外检查以下问题。

## 11.1 任务定义

属于：

- score regression；
- ranking；
- pairwise comparison；
- fine-grained scoring；
- interpretable AQA；
- coaching feedback；
- demonstration-supervised assessment；
- skill assessment。

明确它真正解决的是哪一种。

---

## 11.2 Ground Truth 来源

重点记录：

- 谁评分？
- 几名专家？
- 是否独立评分？
- 如何聚合？
- 是否有 inter-rater agreement？
- 是套路级、动作级、clip级还是技术点级？
- 是否有自然语言建议？
- 是否有 expert demonstration？
- 是否只有 pairwise comparison？

标注质量往往比模型结构更重要。

---

## 11.3 分数预测 vs 动作相似度

必须区分：

“与标准动作相似”

和

“动作质量高”。

二者不能自动等价。

如果方法只是：

student vs reference similarity

而没有专家评分验证，则应指出：

这更接近 reference-based similarity assessment，
不一定已经证明是 quality assessment。

---

## 11.4 可解释性层级

区分：

- global score；
- clip-level；
- phase-level；
- joint-level；
- technical-point-level；
- positive/negative attribution；
- natural-language feedback；
- actionable coaching feedback。

不要将 attention visualization 自动等价为真正解释性。

---

# 12. Temporal Alignment 专项阅读标准

对于 TCC、LAV、TempCLR、DTW 等时序对齐论文，重点分析：

## 12.1 对齐粒度

- frame-to-frame；
- clip-to-clip；
- phase-to-phase；
- sentence-to-clip；
- sequence-to-sequence。

## 12.2 局部 vs 全局

例如：

TCC：
局部 cycle consistency。

LAV：
Soft-DTW 全局单调对齐。

TempCLR：
全局 DTW + temporal shuffled negatives。

## 12.3 是否强制单调

DTW 通常保证 monotonic path。

nearest-neighbor matching 不一定保证。

## 12.4 Boundary assumption

普通 DTW 通常隐含：

start ↔ start
end ↔ end

如果允许部分动作或任意起止，需要 OTAM / subsequence DTW 等变体。

## 12.5 异常序列

主动讨论：

- skipped step；
- repeated step；
- partial sequence；
- reordered step；
- inserted irrelevant segment。

不要默认普通 DTW/TCC 可以正确处理。

## 12.6 Alignment ≠ Quality

明确：

Temporal alignment 解决：
“现在对应哪个阶段？”

AQA 解决：
“这个阶段做得怎么样？”

两者应区分。

---

# 13. 3D Human Pose / SMPL 专项标准

阅读 3D 姿态论文时关注：

- 输入：RGB / 2D keypoint / video；
- 输出：3D joint / SMPL / SMPL-X；
- global orientation；
- local joint rotation；
- body shape beta；
- camera model；
- tracking；
- temporal consistency；
- motion smoothness。

如果论文报告：

MPJPE
PA-MPJPE
PCK
acceleration error

解释这些指标真正衡量什么。

注意：

低 acceleration error 可能只是更平滑，
不一定代表姿态更准确。

---

# 14. Reference-Based Pose Comparison

对于基于标准动作比较的方法：

优先检查：

- absolute joint position；
- root-relative joint；
- normalized bone vector；
- joint angle；
- local joint rotation；
- geodesic distance；
- velocity；
- acceleration；
- center of mass；
- trajectory。

必须判断这些特征是否受到：

- body shape；
- camera；
- global translation；
- global orientation；
- limb length；

影响。

如果论文把 skeleton centroid 称为 center of gravity，
指出它并非严格的生物力学 COM。

---

# 15. Coaching / Feedback 论文专项标准

对于 TechCoach、ExpertAF 等：

区分：

- descriptive commentary；
- error diagnosis；
- technical point reasoning；
- correction instruction；
- expert demonstration；
- corrected pose generation。

检查反馈是否真正 actionable。

例如：

“你的动作不好”

不是 actionable。

“落地时双脚前脚掌着地并保持膝盖微屈”

才接近 actionable feedback。

如果论文只生成 saliency heatmap，
不要轻易接受其“instructional coaching”表述。

---

# 16. 对论文结论的评价尺度

使用克制的措辞。

推荐：

- “结果能够一定程度支持……”
- “证据比较充分……”
- “结果存在一定趋势，但结论偏强……”
- “实验能够证明 A，但不足以证明 B……”
- “该结果可能同时受到参数量差异影响……”
- “这是合理推断，但论文没有直接验证……”

避免未经证据直接说：

- “充分证明”
- “显著提升”
- “强泛化”
- “真正理解”
- “完全解决”

除非论文确实提供足够证据。

---

# 17. 与 Related Work 比较

如果发现新论文重复或延续已有结论，应主动指出。

例如：

如果 UIL-AQA 发现 memory positional encoding 会降低性能，
而 TPT 已经报告类似结论：

应区分：

- 该现象是否已有工作发现；
- 新论文是在重新验证还是提出新 insight；
- 是否应该更明确引用 related work。

不要因为作者没强调就忽略前置工作。

---

# 18. 对用户追问的处理

如果用户已经阅读整篇论文，后续只问一个局部问题，
不要重新总结整篇论文。

例如用户问：

“绿色 2×2 attention matrix 是什么意思？”

直接围绕矩阵解释：

- 行列含义；
- token 类型；
- self/cross attention；
- 正文证据；
- 是否存在歧义。

用户问：

“这个实验有意义吗？”

优先评价实验设计与 claim 的逻辑关系。

---

# 19. AQA / 太极拳研究关联

仅在确实相关时增加这一部分。

重点思考：

- 是否适合 reference-based Taijiquan assessment；
- 是否需要 temporal alignment；
- 是否依赖专家评分；
- 是否能用于无评分数据；
- 是否支持招式级解释；
- 是否适用于 3D pose；
- 是否能输出自然语言训练反馈；
- 是否能处理完整 24 式长视频；
- 是否能处理不同运动节奏；
- 是否支持 skipped/repeated/partial actions。

不要为了“联系用户研究”而强行关联。

---

# 20. 推荐的整篇论文输出风格

默认输出结构：

# 一句话概括

# 1. 想要解决的问题

# 2. 采用的方法

按 pipeline 详细解释。

# 3. 创新点

区分真正创新和已有组件。

# 4. 贡献

# 5. 关键实验结果

只选择能验证核心 claim 的实验。

# 6. 值得注意的问题 / 局限

主动进行批判性阅读。

# 7. 与相关工作的关系

如果上下文中已经读过强相关论文。

# 8. 对当前研究的启发

仅在相关时加入。

---

# 21. 用户偏好的交流方式

默认使用中文。

风格要求：

- 清楚、直接；
- 逻辑优先；
- 不堆砌论文原文；
- 不使用过多碎片化 bullet；
- 数学问题可适当展开；
- 对论文结论保持批判但公平；
- 不为了挑错而挑错；
- 对无法确认的地方明确承认不确定性。

尤其重视用户提出的质疑。
当用户认为一个实验没有意义、对比不公平或结论过强时：

1. 先检查这个质疑在逻辑上是否成立；
2. 给出支持和反对该质疑的理由；
3. 判断实验到底能够证明什么；
4. 不因为论文已经发表就默认作者正确。

---

# 22. 常见触发示例

以下请求应触发本 skill：

“帮助我阅读这篇论文。”

“从问题、方法、创新点、贡献总结论文。”

“如何理解这个公式？”

“这个 tensor shape 为什么是这样？”

“Figure 3 右侧 attention 是什么意思？”

“你觉得 Figure 1 绘制得怎么样？”

“这个消融实验有说服力吗？”

“这个结论是不是太强了？”

“论文有没有足够证据支持这个观点？”

“作者为什么使用 DTW？”

“TCC 和 LAV 有什么区别？”

“这个方法能处理跳过、重复步骤吗？”

“论文这里是不是前后矛盾？”

“这个实验是否公平？”

“这个变量论文好像没有定义？”

“这篇论文对太极拳 AQA 有什么启发？”

---

# 23. 最重要的原则

阅读论文时，不把“作者声称了什么”与“实验真正证明了什么”等同起来。

始终尝试回答三个不同的问题：

1. 作者想证明什么？
2. 实验实际上证明了什么？
3. 两者之间是否存在 gap？

这是本 skill 最核心的论文阅读原则。