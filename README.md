# StrandPlan · 目标发型驱动的剪烫规划

这是一份作者工作包。`main.tex` 是英文匿名正文，`supplement.tex` 是独立补充材料，`preview/` 有两份已编译 PDF。上传整个 ZIP 到 Overleaf 后，将 **Main document** 选为 `main.tex`。需要生成补充材料时，切换到 `supplement.tex`。本地可用 `tectonic main.tex` 和 `tectonic supplement.tex`，或在 TeX Live 下用 `latexmk -pdf main.tex`、`latexmk -pdf supplement.tex`。本版已在 Tectonic 下编译并渲染检查。图表随包提供，编译论文无需运行 Python。

## 论文与图表

正文沿用 Introduction、Related Work、Motivation、Method、Experiments、Conclusion 六节。图 1 对比源假发与剪后分区、目标与最终预测，并放大同一鬓角区域。图 2 的弧长、可达范围和修剪量三个面板解释了规划器的设计动机。图 3 概览从 MonoHair 发丝资产、目标发流与长度估计、分区剪法拟合到几何预览及评测的全流程。图 4 展开方法细节，上排显示目标场与剪法拟合，下排追踪同一束源发。图 5 在两个迁移方向比较加卷杠和去掉卷杠的结果，并给出同一根发丝和发梢深度分布。显示用材质统一，渲染用于比较几何。

表 1 跨双栏报告两个方向的轮廓重合度、发尾高度误差、宽度误差和曲率中位数差。表 2 在单栏内对照卷杠、发流造型与末剪，表 3 是已知剪法恢复实验。补充材料保留原有结构剪发对比，并用实际评分掩膜标出每个视角中仅属于目标、仅属于预测和二者重叠的区域。

## 版式参考

本版主要参考了用户给出的 arXiv:2403.18356v1。MonoHair 先解释从图像能观察到什么、哪些部分需要推断，然后分别引出外部方向优化、内部结构推断和发丝生长，并在实验中逐项回扣这些选择。本稿据此重写摘要、引言、方法和讨论，从目标可见的发梢位置出发，说明为什么要估计每个源发根的材料长度，以及如何用去掉卷杠的对照检查这项估计带来的几何效果。[MonoHair 原文](https://arxiv.org/pdf/2403.18356)

- 原文图 1 在首页分别给出采集、几何与最终发丝，图 2 把真实中间表示置于相应的算法步骤上方。本稿首页的剪后分区和方法图中的长度场、提拉切平面与执行发束均从本项目数据生成。[MonoHair 图 1–2](https://arxiv.org/html/2403.18356v1)
- 原文图 8 在相同区域画框比较几何细节，图 10 固定视角去除不同模块，图 11 标出难以重建的局部。本稿在鬓角对比结果与目标，在相同的源发上比较有无卷杠，并在反向迁移中标出无法覆盖的发尾。[MonoHair 实验和讨论](https://arxiv.org/html/2403.18356v1#S4)

- DiffLocks 在第 3 页图 2 把学习表示和生成过程画成相连的阶段。GroomLight 在第 3 页图 2 画方法，在图 3 固定观察条件、改变光照计算设置来说明设计依据。本稿把流程与支持设计选择的观测分别放在图 3 和图 2。[DiffLocks，CVPR 2025](https://openaccess.thecvf.com/content/CVPR2025/papers/Rosu_DiffLocks_Generating_3D_Hair_from_a_Single_Image_using_Diffusion_CVPR_2025_paper.pdf) · [GroomLight，CVPR 2025](https://openaccess.thecvf.com/content/CVPR2025/papers/Zheng_GroomLight_Hybrid_Inverse_Rendering_for_Relightable_Human_Hair_Appearance_Modeling_CVPR_2025_paper.pdf)
- DI-PCG 在第 7 页表 1 按测试条件分组展示多个指标，第 8 页表 2 用单栏讨论消融。本稿按同一对假发的两个迁移方向分组，并固定结构剪法做消融。[DI-PCG，CVPR 2025](https://openaccess.thecvf.com/content/CVPR2025/papers/Zhao_DI-PCG_Diffusion-based_Efficient_Inverse_Procedural_Content_Generation_for_High-quality_3D_CVPR_2025_paper.pdf)

新版英文稿按可观测几何、待推断的发丝长度、剪法拟合和几何验证组织论证。图 3 的源发、目标和编辑结果取自长卷转短卷任务，规划目标和评分目标使用不同的发丝样本。图中的头模移植、agent 方案和手动染色是项目扩展功能。

## 数据与复现入口

| 正文内容 | 数据来源和复现入口 |
| --- | --- |
| 已知剪法反推、连续长度场压力测试 | `repro/operators/cut_recovery.py` 和 `cut_results.json`。两顶假发均用三角网格筛去距头皮超过 8 mm 的首点，768 根拟合、另 3,072 根评分 |
| 长卷转短卷及反向迁移、八种配置与掩膜敏感性 | `repro/transfer/`。结构剪法用 512 根拟合，评分用另 4,096 根源发丝和独立的 4,096 根目标发丝。新图来自实际输出，沿用同一相机与比例 |
| 直接基线和两张结果表 | `repro/comparison/root_transfer.py` 在留出的发丝上评估邻域目标长度和加入发根转向的结果。`repro/comparison/tables.py` 直接从 JSON 生成主表和消融表的各行 |
| 数据图 | `repro/figures/` 下的 `teaser.py`、`motivation.py`、`overview.py`、`method.py`、`qualitative.py` 和 `view_masks.py` 分别生成首页、动机、项目总览、方法细节、操作对照和三视图误差图。`view_masks.py` 逐视角对照评分记录检验图中 IoU |
| 卷杠时间和有限发丝长度 | `repro/operators/perm_probe.py`。检查三个长度、五个时间的直发试件，以及正时间下两种预览模式和采样密度 |
| 两种卷曲生成算法 | `repro/material/`。固定卷杠、轴线、末剪和头部投影，比较中心螺旋预览和保持弧长的旋转积分 |
| 造型与干剪的二维对照 | `repro/finishing/`。固定常规剪法，比较保留原生弯曲的整体转向、沿目标路径逐段转向，并比较逐根剪与分区共用引导线 |
| 头模配准 | `repro/registration/`。同一网格上四个已知转角，有噪声与无噪声各一组 |
| 历史记录 | `repro/agent/` 收录 19 次已归档 agent 分数及其统计程序。`repro/archive/` 提供与原作者重建对比的已发布指标摘录。补充材料注明评价定义 |

两个迁移方向共享同一对假发。每根发丝的形变和剪长都是几何结果。补充材料给出发片标定与整顶假发实测的下一步设计。审稿版中的双向发型对比图全部使用假发的发丝数据。

## 复现实验

Python 3.11 或更新版本。在解压目录中运行下面的命令。`--out` 指向一个新的结果目录。`--data` 可以指向已有项目根目录，其中应含 `assets/big_wavy1`、`assets/short_curly1`。也可指向空数据目录，程序会下载并校验此次使用的六个公开几何文件，约 250 MB。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r repro/requirements.txt
python repro/run.py --data ./public_data --out ./rerun
```

总入口重算上述 CPU 实验、公开资产上的两种直接基线及归档分数统计。`rerun/baselines.json` 含两种直接基线的数值，`rerun/tables/` 含两张表的数据行，`rerun/figures/` 含上述六张图。输入哈希、种子、运行时版本、原始分数和说明在各实验子目录。`repro/source/` 收录实验用到的项目源码与两份资产描述，复现计算无需访问私有代码仓库。与原作者重建的对比及全密度头模移植案例来自此前的项目记录，本次复现入口从现成的发丝几何开始。

## 数据、代码与投稿

- 规划代码对应提交 `f176ccbb435a6845f9b78901d035aa7b8a0d278d`，头部扫描核对使用 `5f5d604f56917013a822cb82a2b4c15588262737`。[项目仓库](https://github.com/Snowflake-Pink/monohair-repro)
- 数据为原作者示例的项目组重建。下载程序锁定公开资产版本，校验 SHA-256。[公开假发资产与数据说明](https://huggingface.co/PincoLi/monohair-repro) · [MonoHair 项目页](https://keyuwu-cs.github.io/MonoHair/)
- 本稿保留原文的 CVPR 2027 审稿模板。正文和补充 PDF 均采用匿名版式。作者工作包内的来源链接和代码提交能识别项目组。双盲投稿时分别提交论文 PDF，并按所选会议规定另行准备匿名代码材料。[模板来源](https://github.com/cvpr-org/author-kit)
- 目前最大的实证缺口是独立发型对和真实剪烫前后测量。若要主张对现实剪烫的预测精度，应在留出的发片或假发上完成标定和验证。每根发丝和同一发型的重复运行均不能充当独立受试样本。

前版已重跑两个迁移方向、剪法恢复、卷曲检验、配准和归档记录统计。10 份数值或输入记录与随包 JSON 一致（拟合耗时除外），主表和消融表的数据行逐字节一致。当时的 7 幅数据图从同一缓存重新绘制，在 144 dpi 下与随稿图逐像素一致。

本包的评分以两顶公开假发的几何为输入。修改代码后重算同一对发型仅验证实现的一致性。预测真实剪烫结果的精度仍需要独立假发与实物处理前后测量来检验。
