# Geodesic Distance 在动作质量评估与人体姿态相关任务中的使用研究

## 执行摘要

本报告围绕“哪些工作在评估动作质量或评估人体姿态时使用了 Geodesic Distance”进行了开放式深度检索。检索覆盖原始学术论文、会议论文、技术报告、项目页与官方/作者维护代码仓库，时间不限，但优先近十年与高影响力工作；检索语言以英文原文为主，并补充了中文语境下常见术语对应。综合结果表明，**直接将 geodesic distance 作为核心损失或评价指标的工作，主要集中在姿态的旋转表示学习与人体表面/形体对应两类问题**；而在**动作质量评估**中，直接、明确使用 geodesic distance 的论文相对稀少，更多出现为**Riemannian/流形轨迹距离**或**以角距离近似 geodesic 结构**的方式。citeturn11view9turn38search2turn30search2turn36view0

从技术形态看，相关工作可以归为三类。第一类是在 **SO(3)** 或 **SE(3)** 上对关节旋转、刚体位姿直接计算 geodesic distance，用作训练损失或评估指标；代表性工作包括 Huynh 对 3D rotation metric 的系统分析、Zhou 等对旋转表示连续性的研究、人体现姿/动捕中的 EventHPE，以及近期“Rigid Body Markers with Geodesic Loss”直接在 SMPL 姿态回归上采用稳定 geodesic proxy loss。第二类是在**人体表面或点云/网格**上使用 geodesic distance，作为 correspondence、keypoint consistency 或形状拓扑监督，例如 HumanGPS 与 SelfGeo。第三类是在**姿态先验**中把人体姿态视为 **SO(3)^K** 或 product-quaternion manifold 上的对象，学习“到可行姿态流形的 geodesic distance field”，典型如 Pose-NDF 与 NRDF。citeturn17view0turn46view0turn19view3turn42view0turn11view5turn24view0

如果从“是否建议在人体姿态/动作质量任务中使用 geodesic distance”这一实践问题出发，结论也比较清楚：**只要监督目标本质上是旋转，尤其是 SMPL 关节旋转、骨骼姿态、刚体朝向，就优先考虑 geodesic distance 或其稳定代理；如果目标是关节点坐标或分数回归，则 geodesic distance通常只应作为辅助项或结构先验，而非唯一目标。** 同时，数值实现上应避免直接无保护地使用 `arccos` 形式，优先采用夹紧、四元数内积代理、或以 6D 连续旋转表示配合 geodesic loss 的组合。citeturn11view9turn38search2turn46view0turn20view1

```mermaid
graph TD
    A[Geodesic Distance] --> B[SO(3) 或 SE(3) 旋转流形]
    A --> C[人体表面 geodesic]
    A --> D[特征流形上的角距离近似]
    A --> E[姿态先验中的 distance field]

    B --> B1[Huynh 2009]
    B --> B2[Zhou 2019]
    B --> B3[EventHPE 2021]
    B --> B4[RBM MoCap 2025]
    B --> B5[Riemannian Pose Estimation 2018]

    C --> C1[HumanGPS 2021]
    C --> C2[SelfGeo 2024]

    D --> D1[MAGR 2024]

    E --> E1[Pose-NDF 2022]
    E --> E2[NRDF 2024]
```

## 检索范围与判定标准

本次检索覆盖四类来源：原始论文与开放获取页面（arXiv、CVF Open Access、ECVA、Springer article/page）、项目页/作者主页、官方或作者维护的 GitHub 仓库，以及为补充语境所需的高质量综述。检索词围绕 `geodesic distance`、`geodesic error`、`geodesic loss`、`geodesic angular distance`、`distance on manifold`、`SO(3)`、`human pose`、`action quality assessment`、`movement quality`、`rehabilitation` 等中英文同义表达展开。检索结果显示：**高相关、高可核验的成果几乎全部来自英文原始论文；中文资料更多是二级解读，而非首发成果。**citeturn14view0turn18view0turn20view0turn35view0turn46view0

本报告将“相关工作”划分为三组。第一组是**动作质量评估**，即研究目标是对动作表现、康复质量、技能水平进行量化评价；第二组是**人体姿态估计/恢复**，即以 2D/3D skeleton、SMPL pose、人体网格或动捕参数恢复为目标；第三组是**其他相关任务**，指虽不直接输出 AQA 分数，但明确把 geodesic distance 用于人体表面匹配、无监督关键点、姿态先验或基础位姿学习的方法。之所以采用这一定义，是因为现实中“geodesic distance”并不总是直接用于最终评分，它也常出现在**中间监督、结构先验、旋转损失**与**评估指标**中。citeturn17view0turn19view3turn24view0turn36view0

需要特别说明的是，“geodesic distance”在人体领域至少有三种不同含义。最常见的是**旋转流形上的 geodesic angle**，即两个旋转之间的最短角距离；其次是**人体表面/网格上的 geodesic distance**，表示沿着曲面而不是穿过空间直线测得的距离；再次是**特征流形或单位球面上的角距离近似**，用来替代欧氏距离以保留 geodesic 性质。报告在每个工作中都会明确指出它属于哪一种，以避免把“骨架欧氏距离矩阵”“表面 geodesic”“SO(3) geodesic”混为一谈。citeturn11view9turn19view3turn36view1turn41view0

## 按领域归纳的相关工作

### 动作质量评估

在直接面向动作质量评估的文献中，**显式写出 geodesic distance / geodesic property 的工作并不多**。较早、较直接的代表是 Som 等在 CVPR 2016 Workshop 的工作，他们强调利用人体固有几何约束与相应度量来衡量 movement quality，将动作表示放到流形上进行比较，而不是仅在欧氏空间中做逐帧差。该工作是“康复/运动质量评估引入 Riemannian 几何”的早期代表。citeturn30search2

与之相关、但更偏“持续学习中的质量分布几何”的，是 MAGR。它不是在关节旋转上直接算 geodesic distance，而是在 **AQA 特征空间**中指出：质量分数关系更符合 geodesic property，欧氏距离会破坏这种关系，因此把特征归一化到单位球面后，使用**角距离**来近似 geodesic distance，并通过图正则把特征距离矩阵与质量分数距离矩阵对齐。换言之，MAGR 体现的是“**用 geodesic 思想约束质量评估特征流形**”，而不是“用关节旋转 geodesic 作为姿态损失”。citeturn35view0turn36view0turn36view1

另一个值得提及的方向是康复动作分析。2017 年 Humanoids 的 “Multi-level Motion Analysis for Physical Exercises Assessment in Kinaesthetic Rehabilitation” 被后续综述作为该方向代表论文引用，说明它在**康复动作评估**中采用了多层级动作表示；结合公开二级片段可见，其统计建模部分涉及流形上的 geodesic distance 与 logarithmic map，不过本次可核验到的开放主源对公式细节支持不如姿态论文充分，因此在本报告中把它列为“相关但细节核验受限”的补充条目。citeturn31search16turn31search4

### 人体姿态估计与恢复

这一类是本次检索中最丰富、最明确使用 geodesic distance 的主战场。首先，Zhou 等关于旋转表示连续性的经典论文虽然本身是更基础的表示学习研究，但其实验直接包含**human pose inverse kinematics**，并且以 **geodesic error** 作为核心误差度量之一；该工作也是后续 6D rotation representation 在人体姿态回归中被广泛采用的重要起点。CVPR 页面显示该文被广泛引用，并明确提到其在人体 IK 实验中使用 geodesic error。citeturn38search2turn38search5

更直接的人体姿态估计实例是 EventHPE。该方法在 SMPL pose 回归时，不采用欧氏距离比较旋转参数，而是明确提出在 **SO(3)** 上计算 predicted/target pose 的 geodesic distance。其第二阶段从事件帧与光流恢复 3D 人体 pose/shape，输入姿态表示为 **6D rotation representation**，再映射为旋转矩阵并与目标旋转在 SO(3) 上求 geodesic pose loss。该文在 DHP19 与自建 MMHPSD 上验证了这一设计。citeturn17view0turn14view0turn13search8

近期还有两类值得重视的工作。其一是 2025 年关于“**2D 到全 3D pose uplifting including joint rotations**”的研究，它系统比较了 rotation matrix、axis-angle、quaternion 等表示与 MSE / geodesic loss 的组合，结论是**rotation matrix + geodesic loss** 表现最佳，而 quaternion 在 MSE 下反而更稳。这说明 geodesic loss 的收益，与旋转表示本身强相关。citeturn29search0turn10search5 其二是 2025 年“**End-to-End Motion Capture from Rigid Body Markers with Geodesic Loss**”，该文直接在 SMPL pose 回归中以 geodesic loss 取代轴角空间 MSE，并进一步提出**数值稳定的 geodesic proxy**，避免经典 `arccos` 形式在小角度附近梯度发散。作者在 AMASS 合成 RBM 数据与 Vicon 实测数据上都表明：加入 geodesic loss 后，MPJPE 与 MPJAE 显著改善。citeturn46view0

### 其他相关任务

这一组包含“与人体姿态强相关、且明确使用 geodesic distance，但最终任务不一定是标准 3D pose benchmark”的工作。

HumanGPS 是典型代表。它不是回归关节角，而是为**人体图像 dense correspondence**学习一种 geodesic-preserving feature。训练时，像素特征间距离被约束去反映这些像素若投影到 3D 人体表面时的**surface geodesic distance**。论文采用稀疏 ordinal geodesic loss、dense geodesic loss 与 cross-view dense geodesic loss 等多重监督，让特征空间保留人体曲面上的内在拓扑关系。citeturn18view0turn19view3turn19view5

Pose-NDF 与 NRDF 则把 geodesic distance 推进到**人体姿态先验**层面。Pose-NDF 把人体姿态视为 **SO(3)^K** 上的点，并学习一个 neural distance field，其零水平集对应 plausible poses；项目页与 arXiv 摘要都强调它在高维旋转流形上直接建模真实姿态流形，而不是把姿态压到高斯潜变量中。NRDF 更进一步，直接把 field 定义为到“可行 articulation manifold”的**Riemannian/geodesic distance**，并通过只用正样本的采样机制学习这种距离场，再用 Riemannian optimizer 把任意姿态投影回可行流形。二者都被用于 inverse kinematics、image-based pose estimation、pose generation 等任务。citeturn11view5turn20view0turn22search6turn24view0turn23search5turn23search17

SelfGeo 则位于“无监督 deformable shape keypoint”与“人体几何一致性”之间。它针对变形物体序列（含人体/服饰/动物），在训练中预计算 point cloud 或表面的 geodesic distance matrix，并要求关键点在相邻帧间保持**期望 geodesic distance**。作者明确指出，纯 geodesic loss 容易在左右对称部位发生 keypoint swap，因此又配合 temporal smoothing loss 共同使用。这个观察对人体姿态尤其重要：**geodesic 约束能保障几何一致性，但不天然解决左右对称歧义。**citeturn42view0

最后，还有两类“边界条目”值得纳入。其一是 Moreno-Noguer 2017 的距离矩阵回归论文：它在人体姿态中明确讨论了 **Geodesic Distance Matrices**，但结论是对 3D human pose regression 不适合使用 GDM，而应使用 EDM；这恰好说明“含 geodesic 术语”不等于“最终采用 geodesic”。其二是 Hou 等 2018 与 Salehi 等 2018 这类非人体、但很有代表性的 pose estimation 工作：它们在 **SE(3)** 上直接使用 Riemannian geodesic distance 作为损失或优化目标，为后续人体旋转 geodesic loss 的工程实现提供了重要参照。citeturn41view0turn20view1turn13search6

## 代表性工作详解

### 基础度量与表示学习

**Huynh, 2009, Journal of Mathematical Imaging and Vision, “Metrics for 3D Rotations: Comparison and Analysis”**。这篇工作不是人体系任务，但几乎是后续所有 “rotation geodesic error/loss” 的基础背景。作者系统比较了多种 3D rotation distance，指出若把旋转看作 **SO(3)** 上元素，则 geodesic angle 是自然、双不变的度量之一；论文还总结出使用四元数在空间与计算上都更高效。对后续人体姿态而言，常用的标准形式是  
\[
d_{\mathrm{geo}}(R_1,R_2)=\left\|\log(R_1^\top R_2)\right\|_2
=\arccos\!\left(\frac{\mathrm{tr}(R_1^\top R_2)-1}{2}\right),
\]
它度量的是两个旋转的最小角差。该论文的价值主要在于**给出为什么“欧氏差”不适合比较旋转，而 geodesic angle 更合适的理论依据**。citeturn11view9

**Zhou et al., 2019, CVPR, “On the Continuity of Rotation Representations in Neural Networks”**。这篇论文证明了四元数、欧拉角等常见表示在神经网络回归中的连续性问题，并提出 5D/6D 连续表示。对本报告最关键的一点是：论文在**human pose inverse kinematics**实验中使用 **geodesic error** 来评价不同旋转表示，并表明连续表示在该任务上更稳。它没有把 geodesic distance 当成唯一创新点，但把它固定为“评估旋转预测质量的标准误差”，深刻影响了后续人体姿态与 SMPL 回归工作。citeturn38search2turn38search5

### 动作质量评估与康复

**Som et al., 2016, CVPR Workshops, “Riemannian Geometric Approaches for Measuring Movement Quality”**。该工作把 movement quality 置于几何约束与相应度量之下，而不是仅看关节角的欧氏差。论文公开摘要表明，它以人体几何约束与相应 metric 为核心来测量 movement quality，因此可视作“将 geodesic / Riemannian distance 引入动作质量评估”的早期直接证据。开放片段没有完整显示公式，但其定位非常明确：**在流形上比较运动，而不是在线性空间上做 naive distance**。citeturn30search2

**Zhou et al., 2024, ECCV, “MAGR: Manifold-Aligned Graph Regularization for Continual Action Quality Assessment”**。该方法不在人体关节旋转上直接计算 geodesic error，而是在 AQA 特征空间中用“球面角距离”来逼近 geodesic property。其关键设计是：先把特征归一化到单位球面，再用特征间角距离构造距离矩阵，并以 KL 对齐到质量分数距离矩阵。公式层面，核心思想可写成  
\[
D_{ij}^{(f)} \approx \arccos(\langle \hat f_i,\hat f_j\rangle),
\]
然后最小化特征距离分布与质量分数距离分布的差异。这里 geodesic distance 的角色是**图正则中的距离定义/结构先验**，不是人体姿态旋转误差。实验上它在 MTL-AQA、FineDiving、UNLV-Dive、JDM-MSA 等持续 AQA 基准上优于强基线。citeturn35view0turn36view0turn36view1

### 人体姿态估计与动捕

**Zou et al., 2021, ICCV, “EventHPE: Event-based 3D Human Pose and Shape Estimation”**。这是一个非常标准、非常干净的“人体姿态里使用 SO(3) geodesic loss”的例子。作者在第二阶段的 ShapeNet 中，从事件帧与由事件推断的光流恢复 SMPL pose/shape。姿态参数并不直接用轴角监督，而是用 **6D rotation representation** 预测每个关节旋转，再转换为旋转矩阵；论文明确写到“instead of using Euclidean distance, we propose to use geodesic distance in SO(3) to measure the distance between predicted and target poses”。因此它的 pose loss 本质上是各关节旋转矩阵之间的 geodesic angle。其损失同时还配合 3D/2D joint position loss 与 translation loss。数据集方面，作者在 DHP19 与自建 MMHPSD 上验证方法，并公开了代码与数据集。citeturn17view0turn14view0turn13search8

**Ludwig et al., 2025, CVPR Workshops, “Efficient 2D to Full 3D Human Pose Uplifting including Joint Rotations”**。这项工作直接回答了很多工程问题：对于 joint rotations，到底应选哪种表示，geodesic loss 是否总比 MSE 好？论文摘要/公开解读显示，作者比较了 quaternion、axis-angle、rotation matrix 等表示与不同损失组合，发现**quaternion 在 geodesic loss 下并不理想，而 rotation matrix 与 axis-angle 在 geodesic loss 下更有优势，其中最佳结果来自 rotation matrix + geodesic loss**。这说明 geodesic loss 的有效性与表示方式存在交互项，不能把“geodesic 一定更好”当作无条件结论。citeturn29search0turn10search5

**Lan et al., 2025, “End-to-End Motion Capture from Rigid Body Markers with Geodesic Loss”**。这篇工作非常值得实践者关注，因为它不仅“用了 geodesic loss”，还正面解决了**数值稳定性**。论文在 SMPL pose 上直接监督 axis-angle / quaternion-derived rotation discrepancies，先从两个旋转四元数的内积导出 canonical geodesic angle，再指出直接使用角度形式在小角度附近梯度会发散，因此提出一个**单调等价、梯度更平滑的 geodesic proxy**。作者明确说明这个代理损失在小角近似下等价于 squared geodesic distance，并在 AMASS 合成 RBM 输入和真实 Vicon 数据上展示：加入 geodesic loss 后，MPJPE 从 143.756 mm 降到 67.115 mm，再配合 pose normalization 可进一步降到 46.725 mm；MPJAE 也从 9.356° 降至 4.652°。这篇工作是当前最清楚展示“geodesic loss 稳定实现”的人体动捕论文之一。citeturn46view0

### 表面 geodesic 与姿态先验

**Tan et al., 2021, CVPR, “HumanGPS: Geodesic PreServing Feature for Dense Human Correspondences”**。这篇工作虽然不是常规意义上的 3D pose regression，但与人体姿态/人体表面理解高度相关。它把每个像素映射到一个特征空间，并要求特征距离反映对应 3D 人体表面上的 geodesic distance。方法上包括三类 geodesic 监督：稀疏 ordinal geodesic loss、dense geodesic loss、cross-view dense geodesic loss。它们分别对应：保持局部 geodesic 次序、用 geodesic 距离对 dense pairwise repulsion 加权、以及跨视角保持 geodesic 一致性。实验显示，相比 triplet-style 设计，dense geodesic supervision 能显著改善 intra/inter-subject correspondence。官方项目页公开了论文与演示，但本次检索未直接发现明确标注的官方 GitHub 仓库链接。citeturn18view0turn19view3turn19view5turn13search13

**Tiwari et al., 2022, ECCV, “Pose-NDF: Modeling Human Pose Manifolds with Neural Distance Fields”**。Pose-NDF 把人体姿态写成 \(K\) 个四元数构成的点，即定义在高维 **SO(3)^K** 域；其学习目标不是直接回归某个动作，而是学习“合理人体姿态流形”的零水平集。项目页明确写到：这种做法“保留 pose 之间的距离”，区别于 VAE 那种把姿态强行压到高斯潜空间的做法。虽然开放摘要没有完整显示训练方程，但其核心可概括为  
\[
F(q)=0 \;\Leftrightarrow\; q \in \mathcal{M}_{pose}, \qquad 
|F(q)| \approx d_{\mathcal M}(q,\mathcal{M}_{pose}),
\]
其中 \(d_{\mathcal M}\) 是姿态流形上的内在距离。它被用于 mocap denoising、occlusion pose recovery、image-based 3D pose reconstruction。官方项目页提供了论文、补充材料与代码。citeturn11view5turn20view0turn22search6

**He et al., 2024, CVPR, “NRDF: Neural Riemannian Distance Fields for Learning Articulated Pose Priors”**。NRDF 可以看作 Pose-NDF 的显式 Riemannian 化。论文直接说明：NRDF 是在高维 product-quaternion space 上的 neural field，学习的是到可行 articulation manifold 的**unsigned geodesic distance**；同时还设计了只用正样本的采样方法，让训练样本的 geodesic distance 服从预期分布。它不只是“借用 geodesic 的灵感”，而是把 geodesic distance 本身当作 distance field 的定义对象。该方法在 pose generation、image-based pose estimation、inverse kinematics 上进行了较系统评估，官方项目页与代码已公开。citeturn24view0turn23search5turn23search17

**Marusic et al., 2024, “SelfGeo: Self-supervised and Geodesic-consistent Estimation of Keypoints on Deformable Shapes”**。SelfGeo 在 deformable 3D point cloud 上预计算 geodesic distance matrix，并把它用于保持 keypoint 在时序中的语义一致与几何一致。其 geodesic loss 的本质，是比较相邻帧 keypoint 概率分布诱导出的**期望 geodesic distance matrix**；作者明确指出 geodesic loss 单独使用时对对称部位 swap 不够鲁棒，因此再配合 smoothing loss。尽管任务是“关键点自监督估计”，但论文展示了 CAPE、ITOP 上的真实人体结果，因此它也是“geodesic distance 在人体姿态相关学习中作为结构一致性监督”的典型例子。citeturn42view0

## 对不同 geodesic 用法的比较分析

### 定义、角色与代表性条目总表

| 工作 | 领域 | geodesic 的对象 | 角色 | 数据集/实验 | 代码与复现 |
|---|---|---|---|---|---|
| Huynh 2009, J MIV citeturn11view9 | 基础度量 | SO(3) 旋转 | 理论 metric 分析 | 非特定数据集 | 无官方代码指向 |
| Zhou et al. 2019, CVPR citeturn38search2turn38search5 | 旋转表示/人体 IK | SO(3) geodesic error | 评价指标 | point cloud、human IK | 论文为主 |
| Som et al. 2016, CVPRW citeturn30search2 | 动作质量评估 | 流形上的 movement metric | 质量度量 | 康复/动作质量场景 | 未检到公开代码 |
| MAGR 2024, ECCV citeturn35view0turn36view0 | AQA | 单位球面角距离近似 geodesic | 图正则/特征对齐 | MTL-AQA、FineDiving、UNLV-Dive、JDM-MSA | MAGR++ 代码已公开 citeturn34search1 |
| EventHPE 2021, ICCV citeturn17view0turn14view0 | 3D 人体 pose/shape | SO(3) 关节旋转 | pose loss | DHP19、MMHPSD | jimmyzou/EventHPE citeturn13search8 |
| HumanGPS 2021, CVPR citeturn18view0turn19view3 | 人体 dense correspondence | 人体表面 geodesic | 特征监督损失 | RenderPeople、Relightables、SMPL 合成/真实 | 项目页公开；未明确检到官方 GitHub citeturn13search13 |
| Pose-NDF 2022, ECCV citeturn11view5turn20view0 | 姿态先验 | SO(3)^K 上到 pose manifold 的 distance field | 先验/投影/优化 | denoising、occlusion recovery、image pose recon | 官方代码已公开 citeturn11view5 |
| NRDF 2024, CVPR citeturn24view0 | 姿态先验 | product-quaternion manifold 上 geodesic distance field | 先验/投影/优化 | pose generation、image pose estimation、IK | hynann/NRDF citeturn23search17 |
| SelfGeo 2024 citeturn42view0 | 无监督关键点/人体几何 | 点云/表面 geodesic | 时序一致性损失 | CAPE、ITOP、DeformingThings4D | 未在检索到的官方页中看到代码 |
| Ludwig et al. 2025, CVPRW citeturn29search0turn10search5 | 2D→3D pose uplifting | SO(3) geodesic loss | 训练损失比较 | 2D/3D uplift + joint rotations | 论文为主 |
| Lan et al. 2025 citeturn46view0 | 稀疏 RBM 人体动捕 | SO(3) geodesic proxy | pose loss | AMASS、Vicon real data | 本次未检到官方代码 |
| Hou et al. 2018 citeturn20view1turn21view1 | 其他 pose estimation | SE(3) Riemannian geodesic | 损失函数 | PoseNet、2D/3D registration、MRI | 依赖 geomstats，论文为主 |

### 优点、缺点与数值稳定性

把 geodesic distance 用在**旋转预测**上的最大优点，是它与任务的真实几何一致：两个关节旋转差多少，直接就由最小角差决定，而不受轴角、四元数、旋转矩阵的具体参数化坐标影响。这也是 EventHPE、Zhou 2019、RBM MoCap 2025 等工作转向 geodesic error/loss 的共同动机。citeturn17view0turn38search2turn46view0

但它也有公认的数值问题。经典  
\[
\arccos\!\left(\frac{\mathrm{tr}(R_1^\top R_2)-1}{2}\right)
\]
或四元数等价形式，在误差接近 0 或接近 \(\pi\) 时，梯度会变得很敏感；如果再叠加浮点误差导致输入落到 \([-1,1]\) 之外，就容易出现 NaN。RBM MoCap 2025 专门指出，直接角度形式在小角度附近会出现梯度奇异，因此提出单调等价、梯度更平滑的代理损失；这与很多工程实现里常见的 `clamp + proxy loss` 做法是一致的。citeturn46view0

在人体表面 geodesic 的情形下，优点则是**保拓扑**。HumanGPS 之所以优于 triplet-only 方法，核心就在于 geodesic distance 能自然反映“两个点在人体表面上是否真的相近”，从而减少左手/右手、前胸/后背等视觉歧义。SelfGeo 同理，利用 geodesic consistency 可以在 deformable setting 中约束关键点不要乱漂。citeturn19view3turn42view0

然而，表面 geodesic 的代价明显更高。HumanGPS 明确使用 Mitchell 等人的 exact geodesic method，并在训练前把 geodesic distance image 离线算好；SelfGeo 也指出，只要表面接触、自交或局部噪声破坏了 geodesic path，监督就会变脏，甚至导致关键点跳到错误部位。这类 geodesic 更像“昂贵但强大的结构监督”，并不适合作为轻量实时系统中的在线主损失。citeturn19view5turn42view0

### 复杂度与表示敏感性

如果 geodesic 是在 **SO(3)** 上逐关节计算，那么复杂度基本是 \(O(K)\)，其中 \(K\) 为关节数；每个关节只需一次矩阵乘法与 `trace/arccos`，或者一次四元数内积及其代理变换，常数开销不大，因此训练时通常可接受。相比之下，**surface geodesic** 往往要在三角网格或点云图上求最短路/近似最短路，预处理和存储成本都明显更高。citeturn19view5turn46view0

表示方面，结论比“geodesic 好不好”更微妙。Zhou 2019 的核心观点是：旋转表示的连续性至关重要，6D 表示在学习上通常更稳；Ludwig 2025 则进一步显示，**rotation matrix + geodesic loss** 是其 uplift 任务中最优组合，而 quaternion 与 geodesic loss 并不总是匹配最好。RBM MoCap 2025 又给出另一种工程取舍：输入可用相对四元数/轴角，监督用 geodesic proxy，以避免 axis-angle MSE 的不连续性问题。综合来看，**`连续表示 + geodesic 型损失` 往往优于 `不连续表示 + 欧氏损失`，但并不存在跨任务无条件最优的一种表示。**citeturn38search2turn29search0turn10search5turn46view0

## 可复现资源与推荐实践

### 可复现资源

从已检到的公开资源看，以下项目最适合直接复现或参考实现。

| 资源 | 说明 |
|---|---|
| EventHPE 官方仓库 `jimmyzou/EventHPE` citeturn13search8 | 事件相机 3D human pose/shape，包含代码与数据说明 |
| Pose-NDF 项目页与代码 citeturn11view5 | SO(3)^K 上人体姿态 distance field prior |
| NRDF 官方项目页与仓库 `hynann/NRDF` citeturn23search5turn23search17 | Riemannian distance field articulated prior |
| HMD-Poser 官方仓库 `Pico-AI-Team/HMD-Poser` citeturn26search7 | 虽不以 geodesic 为主损失，但可作为稀疏输入人体动捕基线 |
| HumanGPS 项目页 citeturn13search13 | 人体表面 geodesic-preserving dense correspondence 演示与论文页 |
| Hou et al. 2018 使用 `geomstats` 思路 citeturn21view1 | 适合参考如何在 SE(3) 上实现 Riemannian loss |
| HumanGPS 明示 TensorFlow 2.0 实现 citeturn19view5 | 适合复现实验型 geodesic feature learning |
| SelfGeo 与 RBM MoCap 2025 明示 PyTorch 实现/训练流程 citeturn42view0turn46view0 | 适合转写 geodesic loss 到现代 PyTorch 训练代码 |

如果只想快速落地 SO(3) geodesic loss，一个稳定、可复用的实现框架可以概括为：先选择**连续旋转表示**（优先 6D，或规范化四元数），训练中转换成旋转矩阵或单位四元数，再用 geodesic angle 或其稳定代理做监督。基于 Huynh、Zhou、RBM MoCap 2025 的结论，我更推荐以下伪代码风格。citeturn11view9turn38search2turn46view0

```python
# 伪代码：稳定的 SO(3) geodesic loss
# 输入：pred6d, gt_rotmat  -> [B, K, ...]
# 假设已有 sixd_to_rotmat()，输出正交旋转矩阵

pred_R = sixd_to_rotmat(pred6d)                  # [B, K, 3, 3]
rel_R  = pred_R.transpose(-1, -2) @ gt_rotmat   # [B, K, 3, 3]

# 标准 geodesic 角
cos_theta = ((rel_R.diagonal(dim1=-2, dim2=-1).sum(-1) - 1.0) / 2.0)
cos_theta = cos_theta.clamp(-1.0 + 1e-6, 1.0 - 1e-6)
theta = arccos(cos_theta)

loss_exact = theta.mean()

# 更稳定的代理：对小角度更稳，适合训练
# 若使用四元数 q_pred, q_gt，可令
# loss_proxy = 1 - <q_pred, q_gt>^2
# 或使用与 geodesic angle 单调等价的 proxy
```

### 推荐实践

如果你的任务是**动作质量评估**，而输入主要是关节坐标、视频特征或评分标签，那么 geodesic distance 不是总该上来就用。更合理的策略是：  
一是若你的模型内部显式回归了关节旋转或 SMPL pose，那么对这部分用 geodesic loss；  
二是若你的任务核心是“质量分数”，geodesic 更适合做**结构正则**而不是最终损失，比如像 MAGR 那样把特征空间做球面归一化，再用角距离建图；  
三是若评估对象是康复动作与模板轨迹的相似度，那么可以考虑 Riemannian trajectory / manifold distance，而不是只看 MPJPE。citeturn36view0turn30search2

如果你的任务是**人体姿态估计、SMPL 回归、动捕恢复**，建议更明确：  
优先选择 6D rotation representation 或规范化四元数；  
训练损失优先用 SO(3) geodesic loss 或稳定代理；  
若需要实时且数值稳，避免直接裸用 `arccos`；  
若下游对局部拓扑语义很敏感，例如 correspondence、surface keypoint、garment-body alignment，则考虑引入 surface geodesic supervision；  
若输入稀疏、噪声大或存在一对多歧义，可加上 Pose-NDF/NRDF 一类 manifold prior。citeturn38search2turn46view0turn19view3turn24view0

最后，一个非常实用的经验是：**把 geodesic distance 用在“它天然定义的空间”里。** 旋转就放在 SO(3) 上比，刚体位姿就放在 SE(3) 上比，人体表面语义就用 surface geodesic，比在笛卡尔参数空间里硬套 L1/L2 更合理。反过来，如果任务目标本身就是 2D/3D 关键点位置，且不涉及旋转歧义，那么 geodesic 并不会自动替代坐标误差；Moreno-Noguer 2017 甚至明确说明，对单图 3D 人体姿态回归来说，**Geodesic Distance Matrices 并不适合该问题，而 Euclidean Distance Matrices 更好**。这条“不要为了 geodesic 而 geodesic”的经验，反而是本次检索里最值得保留的负例启示。citeturn41view0turn20view1