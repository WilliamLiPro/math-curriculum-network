# 数据说明（data/ 与 review/ 中的 CSV）

所有 CSV 均为 **UTF-8 with BOM**（`utf-8-sig`），逗号分隔，首行为表头。编码脚本与读者脚本都按 `utf-8-sig` 读取。

## 通用约定

- **知识点 ID**：`课程代码.序号`，例如 `LA.5.4`。课程代码见下表；序号在课程内部连续，不代表教学顺序。
- **边的方向**：`source` 为前置（先修 / 工具 / 来源结构），`target` 为依赖方。论文中的全部图指标在**无向化**后计算，方向信息仅用于关系判定与叙述。
- **学期**：`1`…`8` 为单学期；`1-2` 表示跨第 1、2 学期开设（高等数学）；`3, 5, 7` 表示该课程在三个学期滚动开设，学生任选其一。

## 课程代码

| 代码 | 课程 | 代码 | 课程 |
| --- | --- | --- | --- |
| `MA` | 高等数学 | `MAT` | 矩阵分析与应用 |
| `LA` | 线性代数 | `NUM` | 数值计算方法 |
| `PR` | 概率论与数理统计 | `FUN` | 复变函数 |
| `OPT` | 最优化方法 | `STO` | 随机过程 |
| `GRP` | 图论与网络优化 | `MLM` | 人工智能数学基础 |
| `INF` | 信息论 | | |

## data/

### `knowledge_points.csv` — 170 行

| 列 | 说明 |
| --- | --- |
| `id` | 知识点 ID，如 `PR.1.4` |
| `course` | 课程代码 |
| `course_name` | 课程英文名 |
| `semester` | 开课学期，见"通用约定" |
| `name` | 知识点中文名（教材小节粒度） |
| `kind` | `概念`(66) / `方法`(72) / `定理`(26) / `应用`(6) |

节点数按课程：MA 58、PR 37、LA 22、OPT 10、FUN 7、MAT 7、NUM 7、MLM 6、STO 6、GRP 5、INF 5。

### `edges.csv` — 235 行

| 列 | 说明 |
| --- | --- |
| `source`, `target` | 知识点 ID |
| `kind` | `course-internal`(201) / `cross-course`(34) |

无自环、无孤立点，图连通。连边三条判据见论文 2.2 节与 `review/PROTOCOL.md`。

### `programme_matrix.csv` — 11 行

`course, course_name, semester` + 四个专业列（`Communication Engineering`、`Network Engineering`、`Artificial Intelligence`、`Data Science`）。值为 `yes` 表示该专业修读；空表示不修。每个专业实修 11 门中的 7–8 门。

### `programme_subgraphs.csv` — 5 行

四个专业诱导子图（`Gm`，保留两端都在该专业课程集内的边）与四专业聚合图：

| 列 | 说明 |
| --- | --- |
| `programme` | 专业名，末行为 `All four (aggregate)` |
| `nodes`, `edges` | 子图规模 |
| `cross_course_edges`, `cross_course_share_pct` | 跨课程边数与占比 |
| `mean_distance`, `diameter` | 平均最短路径、直径（无向、步数） |

### `case_demands.csv` — 79 行

12 个工程问题的必需知识点清单（一个知识点可被多个问题共享，故 79 > 43）。

| 列 | 说明 |
| --- | --- |
| `case_id` | `C1`…`C12` |
| `case_name` | 问题中文名 |
| `programme` | 归属专业；`甲/乙` 表示该问题同时服务两个专业 |
| `required_point` | 必需知识点 ID |
| `course` | 所属课程英文名 |

### `candidate_links.csv` — 44 行

专家确认后的候选连接池（14 条原始提名 + 30 条采纳的提案）。

| 列 | 说明 |
| --- | --- |
| `source`, `target` | 知识点 ID |
| `selected` | `yes`(8) / `no`(36) |
| `selection_step` | 被选中的次序 1…8（未选中为空） |
| `loo_gain` | 留一边际贡献（去掉该边后 J 的回升量），未选中为空 |
| `note` | 提案来源与关系类型标记：`second review: pre/tool/gen/equ`；`definitional, never selected` |

### `candidate_links_original14.csv` — 14 行

扩充前的 14 条提名（字段同上，`loo_gain` 为 14 条池下的值），用于对照"扩充候选池后结果是否稳定"。

## review/

| 文件 | 说明 |
| --- | --- |
| `candidate_links_confirmed.csv` | 44 条逐条裁决：`origin`（original14 / proposed_extra）、`type`（pre / tool / gen / equ）、`rationale`（裁决理由，含数学依据与方向）、`expert_decision`（accept / revise / reject） |
| `case_distances_confirmed.csv` | 12 个案例的 `before`, `after` 平均拓扑距离 |
| `budget_curve_confirmed.csv` | k = 0…14 条时的 `hours`, `J`, `reduction_pct` |
| `kappa_results.md`, `kappa_results.json` | Fleiss κ：二元 0.72；四标签 0.71 [0.59, 0.81]；三标签 0.76 [0.59, 0.90]（n = 37） |
| `PROTOCOL.md` | 编码协议：粒度、三条件、分歧处理、抽样方案 |
| `codebook.md` | 编码手册（判定树与示例） |
| `training_examples.md` | 训练样例 |
| `sample_pairs_named.csv` | 37 对抽检样本及三名编码者的判定 |
| `candidate_review_sheet.md` | 31 条提案的审查表（含 1 条否决） |
| `RESULTS_REPORT.md` | 全量复算报告 |

## 复现提示

- `code/verify_numbers.py` 只用标准库，读 `data/` 中的 4 个文件（知识点、边、候选连接、案例需求）即可复算论文全部结构指标。
- 距离均为**步数**（无权最短路），全局效率取 $E=\frac{1}{n(n-1)}\sum_{i\ne j}1/d_{ij}$，循环秩取 $\mu=m-n+c$。
- 长距离点对的统计基数：14365 个无序点对（170 个节点的完全图）。
