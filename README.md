# StrandPlan · 目标发型驱动的剪烫规划

[完整论文（正文、参考文献与附录）](preview/main.pdf) · [仅正文与参考文献](preview/main-only.pdf) · [仅附录](preview/supplement.pdf) · [正文图览（图 1–12）](preview/figure-atlas.pdf)

## 修改与编译

论文的标题、摘要、所有章节、图注、公式、表格数据和补充材料都在 [main.tex](main.tex)。在 Overleaf 将 **Main document** 设为 `main.tex`，即可用左侧大纲跳到要修改的章节。要改某张图或表，可以搜索源码注释，例如 `% Figure 4 |`、`% Table 1 |` 或补充材料的 `% Figure S1 |`。图注在图片下方的 `\caption` 中，表格数值直接写在对应的 `tabular` 环境里。

默认编译完整论文。第 1–9 页是原版正文与参考文献，第 10 页起是附录 A–J，图表独立编号为 S1、S2 等。三个导出选项共用 `main.tex`，可在文件顶部切换。

| 导出内容 | 文件顶部的设置 |
| --- | --- |
| 完整论文（默认） | `\mainpapertrue` 和 `\includeappendixtrue` |
| 仅正文与参考文献 | `\mainpapertrue` 和 `\includeappendixfalse` |
| 仅附录及其参考文献 | `\mainpaperfalse` |

本地在仓库根目录运行 `tectonic main.tex` 或 `latexmk -pdf main.tex`。在 Overleaf 修改开关后重新编译即可。

文献条目在 [main.bib](main.bib)，文中的引用在 `main.tex`。替换图片时可在 `\includegraphics` 中查看对应的文件路径。仓库已附排版用图和编译预览。

## 论文与图表

正文共 12 张图、3 张表。图 1 将原片中的长发供体与扫描头上的四视角预测和目标并置。图 2、3 解释发丝如何重建，以及弧长、可达距离与末剪预算为何需要分别考虑。图 4 展示剪烫操作，图 5 对照扫描头模上同一鬓角的卷束细节。图 6 用整头画面、单圈卷杠几何和头皮长度分布连接输入与剪长，图 7 展示头模配准与发丝片段恢复。图 8 演示同一发丝如何经过两次导引裁剪。图 9 对照卷绕开关，图 10 对照末剪上限。图 11、12 分别检查扫描头上逐项加入操作的效果，以及卷曲模型的弧长误差。

扫描头模案例使用 145,304 根已附着的供体发丝，完整方案的三视图平均 IoU 为 0.846（图 1、5、11）。假发长转短实验评估 4,096 根留出源发丝和 4,096 根独立目标发丝，完整方案为 0.829（表 1、图 9、10）。

## 镜头与实验的接续

| 正文位置 | 该图回答的问题 | 编辑与复现 |
| --- | --- | --- |
| 第 3 页 · 图 4 | 剪、卷、末剪各怎样作用于发丝？三行从输入读到结果，右侧是同一根受评发丝的几何变化，底部给出材料去向。 | `repro/figures/architecture/`。原片 16 个裁片来自 15 帧；中间的卷杠画面取自第 3347 帧，卷圈在杠端外露。 |
| 第 4 页 · 图 6 | 目标轮廓怎样给出各发根的长度需求？同机位的两帧显示轮廓外的发尾被标记并脱落。单圈展开图解释轴向距离与材料弧长之比，头顶视图给出 4,096 个发根的请求值。 | `repro/figures/operator_context/`。原片帧号 3841、3865。整头演示与右侧留出实验各自注明来源。 |
| 第 6 页 · 图 9 | 固定剪法、造型和末剪要求，开关卷绕后会怎样？每行在同一相机和比例下依次展示源发型、关卷绕、开卷绕与目标。 | `repro/figures/winding_film/` 的图像与数值重建自两组假发实验。 |
| 第 7 页 · 图 10 | 同一方案限制末剪 30 mm，最后会多留下多少？图 4 的同一发根用于追踪材料。右侧对齐两种预算的正、侧、顶视图掩膜。 | `repro/figures/trim_diagnostic/`，包括评分掩膜与独立复算入口。 |

剪发用蓝色、卷杠用紫色、末剪用赭色，青色用于发流或关闭卷绕的对照。图 10 的残差掩膜沿用图 11 原片的色义：淡金为仅预测、蓝为仅目标、近白为重叠。原片中标记多余发尾的红色保留。各图提供文字标签，阅读曲线时还可以按线型区分。

当前四张双栏图的可编辑 SVG 分别为 `figures/modular_method.svg`、`figures/operator_context.svg`、`figures/winding_film.svg` 和 `figures/trim_diagnostic.svg`。各目录的 README 提供独立重建命令，含视频截图的目录附有可重解的帧号和裁框。

补充材料中，图 S4 展示两种迁移方向的五区卷杠。表 S2 从同一批留出发丝逐根统计分区剪后的材料余量，区分已经剪短、30 mm 内可修齐和超出末剪预算三种情况。表 S3 比较造型与修剪引导，表 S4 检查轮廓 IoU 对像素大小和形态学处理的敏感性，图 S5 给出对应的三视图。表 S10 在固定发束上对照卷绕模型的轴向可达距离和弧长误差。附录最后列出了待开展的发片标定与整顶假发验证。

可编辑 SVG 和供排版的 PDF 在 `figures/modular_method.*`。模块颜色、分组、箭头和字样都在 `repro/figures/architecture/draw.py` 中设置。基础数据、照片来源和独立重绘命令在同目录的 `README.md`。

## 11 月 29 日图像修订

相对于早期的「视频图版」，正文新增 18 个视频时刻和 30 个裁片，补充材料新增 3 个视频时刻和 3 个裁片。图 11 的每列从同一帧裁出发型和三个轮廓，因此 16 个裁片对应 4 个时刻。图 5 与图 S8 的固定视角比较使用影片展示的仓库原始渲染，保留原图分辨率。这些渲染另计。源视频 SHA-256、帧号和裁框见下方的制图目录。图中的视频动画用于解释机制。表格及量化曲线使用项目的数值记录。

参考用户提供的 MonoHair 论文首页的输入与结果并置、图 2 的逐步中间表示，以及实验图中固定视角的局部放大，重新组织了正文。参考 PDF 与原始视频保存在作者本机。图版比较、插图和论文编译使用随包文件即可完成。[MonoHair 原文](https://arxiv.org/pdf/2403.18356)

## 数据与复现入口

| 正文内容 | 数据来源和复现入口 |
| --- | --- |
| 已知剪法反推、连续长度场压力测试 | `repro/operators/cut_recovery.py` 和 `cut_results.json`。两顶假发均用三角网格筛去距头皮超过 8 mm 的首点，768 根拟合、另 3,072 根评分 |
| 长卷转短卷及反向迁移、八种配置与掩膜敏感性 | `repro/transfer/`。结构剪法用 512 根拟合，评分用另 4,096 根源发丝和独立的 4,096 根目标发丝。新图来自实际输出，沿用同一相机与比例 |
| 直接基线和两张结果表 | `repro/comparison/root_transfer.py` 在留出的发丝上评估邻域目标长度和加入发根转向的结果。`repro/comparison/tables.py` 直接从 JSON 生成主表和消融表的各行 |
| 论文图像 | `repro/figures/film_art/` 保留早期排版与操作示意的素材。首页、方法总图和卷绕对照的当前制图目录分别为 `teaser_film/`、`architecture/` 和 `winding_film/`。视频重建和工具特写见 `film_reconstruction/` 和 `film_operations/`。新图的帧号、裁片和制图脚本分别在 `film_inputs/`、`cut_guides/`、`scan_ladder/`、`visual_cases/`。其余数据图使用 `repro/figures/` 中同名脚本。 |
| 卷杠时间和有限发丝长度 | `repro/operators/perm_probe.py`。检查三个长度、五个时间的直发试件，以及正时间下两种预览模式和采样密度 |
| 两种卷曲生成算法 | `repro/material/`。固定卷杠、轴线、末剪和头部投影，比较中心螺旋预览和保持弧长的旋转积分 |
| 造型与干剪的二维对照 | `repro/finishing/`。固定常规剪法，比较保留原生弯曲的整体转向、沿目标路径逐段转向，并比较逐根剪与分区共用引导线 |
| 头模配准 | `repro/registration/`。同一网格上四个已知转角，有噪声与无噪声各一组 |
| 历史记录 | `repro/agent/` 收录 19 次已归档 agent 分数及其统计程序。`repro/archive/` 提供与原作者重建对比的已发布指标摘录。补充材料注明评价定义 |

两个迁移方向共享同一对假发。每根发丝的形变和剪长是几何结果。补充材料给出发片标定与整顶假发实测的设计。

## 复现实验

Python 3.11 或更新版本。在解压目录中运行下面的命令。`--out` 指向一个新的结果目录。`--data` 可以指向已有项目根目录，其中应含 `assets/big_wavy1`、`assets/short_curly1`。也可指向空数据目录，程序会下载并校验此次使用的六个公开几何文件，约 250 MB。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r repro/requirements.txt
python repro/run.py --data ./public_data --out ./rerun
```

总入口重算上述 CPU 实验、公开资产上的两种直接基线及归档分数统计。`rerun/baselines.json` 含两种直接基线的数值，`rerun/tables/` 含两张表的数据行，`rerun/figures/` 含本次视频图版和双向迁移数据图。输入哈希、种子、运行时版本、原始分数和说明在各实验子目录。`repro/source/` 收录实验用到的项目源码与两份资产描述，复现计算无需访问私有代码仓库。与原作者重建的对比及全密度头模移植案例来自此前的项目记录，本次复现入口从现成的发丝几何开始。

实验重算后，可将 `rerun/tables/{main_rows,ablation_rows}.tex` 和 `rerun/agent/table_rows.tex` 中生成的数据行复制到 `main.tex` 对应表格，分别是正文表 1、表 2 和补充表 S9。表 S2 的计数和长度误差保存在 [trim_budget.json](repro/transfer/trim_budget.json)。已有几何缓存时，可单独运行下列命令重算。

```sh
python repro/transfer/trim_budget.py --work rerun/geometry --output rerun/transfer/trim_budget.json
```

## 数据、代码与投稿

- 规划代码对应提交 `f176ccbb435a6845f9b78901d035aa7b8a0d278d`，头部扫描记录核对使用 `5f5d604f56917013a822cb82a2b4c15588262737`。供体片段补全和新增实验对应 `d9be034468b7050477772d6ad2530c310c3205c8`。[项目仓库](https://github.com/Snowflake-Pink/monohair-repro)
- 数据为原作者示例的项目组重建。下载程序锁定公开资产版本，校验 SHA-256。[公开假发资产与数据说明](https://huggingface.co/PincoLi/monohair-repro) · [MonoHair 项目页](https://keyuwu-cs.github.io/MonoHair/)
- 本稿保留原文的 CVPR 2027 审稿模板。完整版及两个单独导出版本均采用匿名版式。作者工作包内的来源链接和代码提交能识别项目组。[模板来源](https://github.com/cvpr-org/author-kit)
- 目前最大的实证缺口是独立发型对和真实剪烫前后测量。若要主张对现实剪烫的预测精度，应在留出的发片或假发上完成标定和验证。每根发丝和同一发型的重复运行均不能充当独立受试样本。

图 10 的六个掩膜 IoU 和两种末剪结果来自同一留出缓存。图 9 的数字来自两个迁移方向的评分。头模补全实验使用独立入口，见 `repro/completion/README.md`。
