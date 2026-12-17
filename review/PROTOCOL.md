# 定稿协议 · 专家复核后如何把扩展池写入论文（B 方向）

> **状态：已完成（2026-12-17）。** 专家已裁决（30 接受 / 1 拒绝），确认池 = 44，
> 论文已按 B 方向更新并重新编译（23 页，0 错误）。最终数字见 `RESULTS_REPORT.md` 第 6 节。
> 以下为当时执行的步骤记录；投稿目录已改为**单一 manuscript.tex 直接编辑**（六片段与
> `_assemble.py` 已删除），工作流见步骤 5 的更新说明。

## 步骤 1 · 专家逐条裁决

打开 `review/candidate_review_sheet.csv`（或对照 `.md`），对 31 条 `proposed_extra` 在
`expert_decision` 列填 `confirm` / `reject` / `revise`，`expert_note` 填理由。
- 14 条 `original14` 默认保留，无需裁决。
- 优先复核 `genuine_omission_flag=yes` 的两条：`MA.7.3–NUM.6`、`PR.2.4–STO.3`。
- `revise` 若涉及端点改动，请直接在 `source`/`target` 修订并备注；脚本按 `confirm` 计入。

## 步骤 2 · 一键重跑主结果

```bash
python scripts/rerun_confirmed.py
```
- 确认池 = 14 原候选 + 被 `confirm` 的提案。若无任何 `confirm`，脚本以 **PROVISIONAL** 模式跑全部 45 并告警。
- 产出（均在 `review/`）：`rerun_results.json`、`case_distances_confirmed.csv`、
  `budget_curve_confirmed.csv`、`fig2_data_confirmed.json`。
- 方法：贪心 + swap 局部搜索；仅当 C(n,8)≤200000 时才穷举（45 池不可穷举）。

## 步骤 3 · 重绘与集群重算

- **图 2**：用 `review/fig2_data_confirmed.json` 经 `scripts/make_figures.py` 重绘（逐案例 before/after）。
- **§4.6 集群 vs 专业**：`scripts/programme_subgraphs.py` 目前读 14 池口径，须改为确认池后重跑，
  得到各专业最优链接集与集群投影，更新表 7 与 0.9% 等数字。
- **表 5/6**：用 `case_distances_confirmed.csv` 与 `rerun_results.json` 的 `marginal` 更新。

## 步骤 4 · 论文须改动的位置（清单）

| 位置 | 改动 |
|---|---|
| 摘要 | 主降幅 23.9%→实算值；"unique optimum by exhaustive enumeration"→"greedy, locally optimal"；候选数 14→确认 N |
| §3.6 候选生成 | 14→确认 N；说明扩展来源与专家确认；**删穷举唯一最优宣称**，改贪心+局部搜索 |
| §3.6 Eq.(6) 与求解 | C(14,8)=3003 穷举 → C(N,8) 不可枚举，贪心+swap 局部最优 |
| §4.3 主结果 | 5.23→3.98 / 23.9% / 3003 唯一 → 实算 J 与降幅；表 5 逐案例 |
| §4.4 表 6 边际 | 以确认池 marginal 重算（最大边际可能仍为课内 PR.1.4–PR.7.2） |
| §4.5 留一 + 预算曲线 | 以 `rerun_results.json` 的 leave_one_problem_out / budget_curve 更新 |
| §4.6 表 7 集群 | 步骤 3 重算后更新 |
| 图 2 | 重绘 |
| §5.5 局限 | 候选池来源局限升级为"已做扩展敏感性，14→N 结论稳健"；保留"判断在上游" |
| §6 结论 | 若复述数字则同步（现结论已压一段、无数字，基本不动） |
| Data Availability | 增列扩展脚本与复核表 |

## 步骤 5 · 重组与验证

**更新后的工作流（单一源文件）**：投稿目录不再有 `_f0–_f5` 片段；直接编辑 `manuscript.tex`。

```bash
python _check.py           # 引文健康检查（读 manuscript.tex）
python _blind.py           # 重生成双盲版（读 manuscript.tex）
latexmk -pdf manuscript.tex
```
- 核对引文健康（_check.py 报告）、交叉引用、无 overfull。
- 核对科学不变量：未改动数字（170/235/14.5%/66/κ/CI/Newmann 12% 等）保持；
  改动数字（主 J/降幅/候选数/表 5/6/7/图 2）须与 `rerun_results.json` 一致。

## 关键宣称变更（务必）

1. **穷举唯一最优 → 贪心局部最优**：45 池 C(45,8)≈2.16×10⁸ 不可全枚举。原稿"confirmed as the
   unique optimum by exhaustive enumeration"在摘要与 §3.6/§4.3 均须改为"greedy solution,
   verified locally optimal by swap search"。审计本就认为优化非新意，此降格无害。
2. **候选池来源**：从"14 条专家手选"改为"N 条（14 原 + 专家确认的扩展）"，并在 §5.5 说明
   扩展提案经专家复核、结论对池扩展稳健（14→45 降幅 23.9%→24.5%，6/8 链接稳定）。
3. **不得**把 AI 提案冒充已验证编码；扩展候选的身份在方法/局限中如实交代。

## 备选（若专家拒绝多数提案）

若确认后池仍接近 14，则主结果基本不变，可退回 **A 方向**（仅加敏感性小节）。
`rerun_confirmed.py` 对任意确认子集通用，无需改脚本。
