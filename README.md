# 网信类专业本科数学课程知识网络（论文配套数据与代码）

本仓库是论文《网信类专业本科数学课程的知识链路分析与补边设计》的配套材料，包含：一个由 **170 个知识点、235 条依赖边**构成的跨课程数学知识网络、经过专家逐条裁决的 **44 条候选补充连接**、12 个工程问题的需求子图，以及**可一键复现全文数字与四张插图**的代码。

数据与代码的用途只有两个：让审稿人和读者能在不安装任何第三方库的情况下复核论文中的每个数字（`code/verify_numbers.py`），以及重绘论文中的四张图（`code/make_figures.py`）。

---

## 1. 目录结构

```
.
├── data/                       知识网络、课程矩阵、工程问题需求、候选连接池
├── review/                     编码手册、专家裁决记录、一致性检验、复算报告
├── code/
│   ├── verify_numbers.py       仅用标准库，从 data/ 重算全文数字
│   └── make_figures.py         重绘正文四张图（600 dpi）
├── figures/                    生成结果
├── requirements.txt
├── CITATION.cff
├── LICENSE                     MIT（代码）
└── LICENSE-DATA                CC BY 4.0（数据）
```

## 2. 快速开始

```bash
pip install -r requirements.txt

python code/verify_numbers.py      # 复核全部数字（无第三方依赖，仅标准库）
python code/make_figures.py        # 生成 figures/ 下四张图
python code/make_figures.py 2      # 只画图 2
```

- `verify_numbers.py` 只读 `data/`，不依赖任何第三方库，输出可直接与论文表格逐项对照。
- `make_figures.py` 需要 `numpy`、`networkx`、`matplotlib`。中文字体按 SimSun → 微软雅黑 → Songti → Noto Serif/Sans CJK 的顺序自动探测；若都没有，脚本会退回默认字体并告警（中文会显示为方框），但不会中断。
- 图 1 的布局用固定随机种子（`spring_layout(seed=20240601, k=0.55, iterations=420)`），同一环境下重绘结果一致。

## 3. 数据文件

| 文件 | 行数 | 内容 | 关键字段 |
| --- | --- | --- | --- |
| `data/knowledge_points.csv` | 170 | 知识点（教材小节粒度） | `id, course, course_name, semester, name, kind` |
| `data/edges.csv` | 235 | 依赖边 | `source, target, kind`（`course-internal` / `cross-course`） |
| `data/programme_matrix.csv` | 11 | 课程 × 四专业开课矩阵 | 四列专业名，值 `yes` 表示该专业修读 |
| `data/programme_subgraphs.csv` | 5 | 四个专业诱导子图与聚合图指标 | `nodes, edges, cross_course_edges, mean_distance, diameter` |
| `data/case_demands.csv` | 79 | 12 个工程问题的必需知识点清单 | `case_id, case_name, programme, required_point, course` |
| `data/candidate_links.csv` | 44 | 专家确认后的候选连接池 | `selected, selection_step, loo_gain`（留一边际贡献） |
| `data/candidate_links_original14.csv` | 14 | 最初的 14 条提名（对照用） | 同上 |
| `review/candidate_links_confirmed.csv` | 44 | 44 条逐条裁决记录 | `origin, type, rationale, expert_decision` |
| `review/case_distances_confirmed.csv` | 12 | 各案例加边前 / 后的平均拓扑距离 | `case_id, before, after` |
| `review/budget_curve_confirmed.csv` | 15 | 预算曲线，k = 0…14 条 | `k, hours, J, reduction_pct` |
| `review/kappa_results.{md,json}` | — | 三编码者 Fleiss κ | 二元 / 四标签 / 三标签三套 |
| `review/PROTOCOL.md`、`codebook.md`、`training_examples.md`、`sample_pairs_named.csv` | — | 编码协议、编码手册、训练样例、37 对抽检样本 | — |
| `review/RESULTS_REPORT.md`、`candidate_review_sheet.md` | — | 复算报告、提案审查表 | — |

字段级说明见 [`data/README.md`](data/README.md)。

## 4. 可复现的关键数字

`python code/verify_numbers.py` 的实际输出（与论文表 3、表 5、4.3 节一致）：

```
knowledge points: 170; csv edges: 235; candidates: 44; selected: 8
                        nodes  edges  cross  share%    mean  diam     eff  cyc
baseline                  170    235     34   14.47  6.3682    14  0.1953   66
+8 selected               170    243     41   16.87  5.7763    12  0.2093   74
+44 candidates            170    279     76   27.24  5.2235    11  0.2291  110

pairs at least 6 steps apart: 64.1% -> 56.5%
pairs at least 10 steps apart: 1295 -> 339 (of 14365 pairs)

case     n   before    after   change
C1      13    5.372    3.846   -1.526
...
mean of per-problem means: 5.2275 -> 3.9481 (-24.5%)
```

| 量 | 值 |
| --- | --- |
| 知识点 / 依赖边 | 170 / 235（课内 201 + 跨课 34） |
| 跨课程边占比 | 34/235 = 14.5%；按专业诱导子图降至 10.0%–11.6% |
| 平均最短路径 / 直径 / 全局效率 / 循环秩 | 6.3682 / 14 / 0.1953 / 66 |
| 加 8 条后 | 243 边、41 跨课（16.9%）、5.7763 步、直径 12、效率 0.2093、循环秩 74 |
| 12 个案例均值 | 5.2275 → 3.9481 步（−24.5%），12 个案例全部下降 |
| 距离 ≥ 6 步的点对 | 64.1% → 56.5% |
| 距离 ≥ 10 步的点对 | 1295 → 339（共 14365 个无序点对） |
| 候选池 | 44 = 14 条提名 + 30 条采纳（31 条提案，否决 1 条） |
| 编码一致性 | Fleiss κ = 0.72（二元）；0.71 [0.59, 0.81]（四标签）；0.76 [0.59, 0.90]（三标签，n = 37） |
| 搜索 | C(44, 8) = 177 232 627，未穷举；前向贪心 + 单交换局部搜索，报告**局部**最优 J = 3.9481 |
| 稳健性 | 留一问题 12/12 仍选 8 条，其中 7 次完全一致；降幅区间 23.3%–25.6% |
| 群方案 vs 专业定制 | 差距 2.0%–6.5%（最差为人工智能，6.5%） |

## 5. 图

| 文件 | 内容 |
| --- | --- |
| `figures/fig1_network.png` | 数学供给网络 G1：11 门课各一色（必修圆、选修方），灰线课内依赖、蓝线跨课程依赖、红色虚线为选中的 8 条；标注 15 个关键知识点 |
| `figures/fig2_timeline.png` | 8 条补充连接按两端课程的开课学期定位（横轴 1–6；菱形表示学期间隔 ≤ 1，箭头表示跨 2 个学期以上） |
| `figures/fig3_cases.png` | 12 个工程问题的平均拓扑距离，加边前 / 后对照 |
| `figures/fig4_budget.png` | 目标函数 J 随补充连接条数的变化（预算曲线） |

## 6. 方法与边界

- **节点粒度**：教材小节（高等数学 58、线性代数 22、概率论与数理统计 37，补充课大纲 53，合并同义项后 170）。
- **连边三条件**：(i) 课内形式先修；(ii) 不同课程指称同一数学结构；(iii) 工程问题同时需要且任课教师确认。
- **编码**：两名数学教师 + 一名教学管理人员独立编码，歧义联席裁定；手册与抽检样本见 `review/`。
- **图是设计对象**，不是给定学习路径：本文用网络指标刻画"碎片化"，并用加边优化改善连通性。
- **边界**：只报告结构指标，未测量任何学生学习结果；12 个工程问题为示例性需求，不是课程评估结论。

## 7. 引用

若使用本仓库的数据或代码，请引用配套论文（见 `CITATION.cff`）：

> 李卫鹏, 齐新社, 王欣. 网信类专业本科数学课程的知识链路分析与补边设计[J]. 高等数学研究（投稿中）.

## 8. 许可

- 代码：MIT，见 [`LICENSE`](LICENSE)。
- 数据与文档：CC BY 4.0，见 [`LICENSE-DATA`](LICENSE-DATA)。署名请引用上述论文。

---

## English

Companion repository for *Cross-course knowledge links in undergraduate mathematics for ICT engineering programmes: a network-topology framework*. It contains the curriculum knowledge network (170 topics, 235 prerequisite edges across 11 courses and four programmes), an expert-adjudicated pool of 44 candidate cross-course links, the demand subgraphs of 12 engineering problems, the coding protocol and inter-coder agreement results, and two scripts: `code/verify_numbers.py` recomputes every reported number from the CSVs alone (standard library only), and `code/make_figures.py` redraws the four manuscript figures. Data are released under CC BY 4.0, code under MIT.
