# -*- coding: utf-8 -*-
"""Reproduce the four manuscript figures from the CSV deposit.

  1  knowledge supply network G1, coloured by course, with the eight selected links
  2  semester placement of the eight selected links
  3  mean topological distance of the twelve engineering problems before / after
  4  objective J as a function of the number of added links (budget curve)

Run:  python code/make_figures.py [1|2|3|4|all]     (default: all)
"""
import csv, os, sys
from pathlib import Path

import numpy as np
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REVIEW = ROOT / "review"
OUT = ROOT / "figures"
OUT.mkdir(parents=True, exist_ok=True)

# First available CJK font wins; without one the Chinese labels render as boxes.
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
]
_font = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)
if _font:
    fm.fontManager.addfont(_font)
    plt.rcParams["font.family"] = fm.FontProperties(fname=_font).get_name()
else:
    print("warning: no CJK font found; Chinese labels may render as boxes", file=sys.stderr)
plt.rcParams["axes.unicode_minus"] = False


def rd(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


EDGES = rd(DATA / "edges.csv")
SELECTED = [tuple(r.split("-")) for r in
            ["LA.5.4-PR.4.4", "PR.1.4-PR.7.2", "NUM.7-PR.5.2", "LA.5.1-MA.12.4",
             "LA.5.6-PR.4.4", "MA.9.5-OPT.7", "PR.2.4-STO.3", "MA.7.3-NUM.6"]]
CASES = rd(REVIEW / "case_distances_confirmed.csv")
BUDGET = rd(REVIEW / "budget_curve_confirmed.csv")

COURSE = {
    "MA":  ("高等数学",            "#1F4E79", "o"),
    "LA":  ("线性代数",            "#1F9E89", "o"),
    "PR":  ("概率论与数理统计",    "#6A3D9A", "o"),
    "OPT": ("最优化方法",          "#E6A23C", "s"),
    "MAT": ("矩阵分析与应用",      "#8E6C8A", "s"),
    "NUM": ("数值计算方法",        "#A67C52", "s"),
    "FUN": ("复变函数",            "#7F9A3D", "s"),
    "STO": ("随机过程",            "#5B8FF9", "s"),
    "MLM": ("人工智能数学基础",    "#B8860B", "s"),
    "GRP": ("图论与网络优化",      "#8C8C8C", "s"),
    "INF": ("信息论",              "#3AA6B9", "s"),
}
ORDER = ["MA", "LA", "PR", "OPT", "MAT", "NUM", "FUN", "STO", "MLM", "GRP", "INF"]

LAB = {
    "MA.12.4": "傅里叶级数", "LA.5.1": "内积与正交化", "LA.5.4": "实对称矩阵对角化",
    "LA.5.6": "正定性", "PR.1.4": "全概率与贝叶斯公式", "PR.2.4": "常见分布",
    "PR.4.4": "矩与协方差矩阵", "PR.5.2": "中心极限定理", "PR.7.2": "极大似然估计",
    "NUM.6": "常微分方程数值解", "NUM.7": "蒙特卡洛方法", "MA.7.3": "二阶常系数线性方程",
    "MA.9.5": "多元条件极值", "OPT.7": "线性规划与单纯形法", "STO.3": "泊松过程",
}


def overlap(b1, b2):
    w = min(b1[2], b2[2]) - max(b1[0], b2[0])
    h = min(b1[3], b2[3]) - max(b1[1], b2[1])
    return max(0, w) * max(0, h)


# ------------------------------------------------------------------ 图1 通栏
def fig_network():
    G = nx.Graph()
    for e in EDGES:
        G.add_edge(e["source"], e["target"],
                   kind="cross" if e["kind"] == "cross-course" else "intra")
    for a, b in SELECTED:
        G.add_edge(a, b, kind="sel")
    pos = nx.spring_layout(G, seed=20240601, k=0.55, iterations=420)

    fig, ax = plt.subplots(figsize=(6.5, 4.05), dpi=600)
    fig.subplots_adjust(left=0.008, right=0.992, top=0.992, bottom=0.232)
    ax.set_axis_off()

    for u, v, d in G.edges(data=True):
        k = d["kind"]
        x, y = [pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]]
        if k == "intra":
            ax.plot(x, y, color="#D3D3D3", lw=0.45, zorder=1, solid_capstyle="round")
        elif k == "cross":
            ax.plot(x, y, color="#2F6DB5", lw=1.05, alpha=0.85, zorder=2,
                    solid_capstyle="round")
        else:
            ax.plot(x, y, color="#D50000", lw=2.2, ls=(0, (4, 1.5)), zorder=3,
                    solid_capstyle="round")

    for code in ORDER:
        nodes = [n for n in G if n.startswith(code + ".")]
        nx.draw_networkx_nodes(G, pos, nodelist=nodes, node_color=COURSE[code][1],
                               node_shape=COURSE[code][2], node_size=26,
                               linewidths=0.55, edgecolors="white", ax=ax)

    # ---- 标注：引线 + 白底标签
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    ax_box = ax.get_window_extent(rend)
    node_px = {n: ax.transData.transform(pos[n]) for n in G.nodes()}
    px_per_pt = fig.dpi / 72.0

    fs = 6.4
    sizes = {}
    for txt in set(LAB.values()):
        t = ax.text(0, 0, txt, fontsize=fs)
        b = t.get_window_extent(rend)
        t.remove()
        sizes[txt] = (b.width + 6, b.height + 3)

    placed, chosen = [], []
    dirs = [(1, 0), (1, 0.5), (1, -0.5), (1, 1), (1, -1), (0.5, 1), (-0.5, 1),
            (0, 1), (0, -1), (-1, 1), (-1, -1), (-1, 0.5), (-1, -0.5), (-1, 0),
            (-0.5, -1), (0.5, -1), (1.6, 0.2), (-1.6, 0.2), (0.2, 1.6), (-0.2, 1.6),
            (0.2, -1.6), (-0.2, -1.6), (1.6, 1), (-1.6, 1), (1.6, -1), (-1.6, -1)]
    radii = [26, 38, 52, 70, 92, 118, 150, 190]
    order_nodes = sorted(LAB, key=lambda n: pos[n][0])

    for node in order_nodes:
        txt = LAB[node]
        w, hh = sizes[txt]
        nx0, ny0 = node_px[node]
        best = None
        for r in radii:
            for dx, dy in dirs:
                nrm = (dx * dx + dy * dy) ** 0.5
                cx = nx0 + dx / nrm * r
                cy = ny0 + dy / nrm * r
                ha = "left" if dx > 0.2 else ("right" if dx < -0.2 else "center")
                va = "bottom" if dy > 0.2 else ("top" if dy < -0.2 else "center")
                x0 = cx if ha == "left" else (cx - w if ha == "right" else cx - w / 2)
                y0 = cy if va == "bottom" else (cy - hh if va == "top" else cy - hh / 2)
                box = (x0, y0, x0 + w, y0 + hh)
                score = 0.0
                out = (max(0, ax_box.x0 - box[0]) + max(0, box[2] - ax_box.x1) +
                       max(0, ax_box.y0 - box[1]) + max(0, box[3] - ax_box.y1))
                score += 3e5 * out
                for pb in placed:
                    score += 4e3 * overlap(box, pb) / (w * hh)
                inside = 0
                for n2, (px, py) in node_px.items():
                    if box[0] - 4 <= px <= box[2] + 4 and box[1] - 4 <= py <= box[3] + 4:
                        inside += 1
                score += 60 * inside
                score += 0.35 * r
                if best is None or score < best[0]:
                    best = (score, box, cx, cy, ha, va)
        _, box, cx, cy, ha, va = best
        placed.append(box)
        n_in = sum(1 for n2, (px, py) in node_px.items()
                   if box[0] - 4 <= px <= box[2] + 4 and box[1] - 4 <= py <= box[3] + 4)
        chosen.append((node, n_in, box))
        ax.annotate(txt, xy=pos[node],
                    xytext=((cx - nx0) / px_per_pt, (cy - ny0) / px_per_pt),
                    textcoords="offset points",
                    ha=ha, va=va, fontsize=fs, color="#111111", zorder=30,
                    bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="none", alpha=0.86),
                    arrowprops=dict(arrowstyle="-", lw=0.45, color="#6E6E6E",
                                    shrinkA=1.0, shrinkB=4.0,
                                    connectionstyle="arc3,rad=0.0"))

    # 图例
    h1 = [plt.Line2D([], [], color="#D3D3D3", lw=1.0, label="课内依赖"),
          plt.Line2D([], [], color="#2F6DB5", lw=1.4, label="跨课程依赖"),
          plt.Line2D([], [], color="#D50000", lw=2.0, ls=(0, (4, 1.5)), label="补充连接")]
    fig.legend(handles=h1, loc="lower center", bbox_to_anchor=(0.5, 0.150), ncol=3,
               frameon=False, handlelength=2.4, handletextpad=0.5,
               columnspacing=1.6, fontsize=7.0)
    h2 = [plt.Line2D([], [], marker=COURSE[c][2], color="none",
                     markerfacecolor=COURSE[c][1], markeredgecolor="white",
                     markeredgewidth=0.55, markersize=5.2, label=COURSE[c][0])
          for c in ORDER]
    leg2 = fig.legend(handles=h2, loc="lower center", bbox_to_anchor=(0.5, 0.010),
                      ncol=6, frameon=False, fontsize=6.9, handletextpad=0.4,
                      columnspacing=1.1, labelspacing=0.45)
    fig.add_artist(leg2)

    # 自检
    bad = sum(1 for i in range(len(placed)) for j in range(i + 1, len(placed))
              if overlap(placed[i], placed[j]) > 6)
    out_ax = sum(1 for b in placed
                 if b[0] < ax_box.x0 - 1 or b[2] > ax_box.x1 + 1
                 or b[1] < ax_box.y0 - 1 or b[3] > ax_box.y1 + 1)
    fig.savefig(os.path.join(OUT, "fig1_network.png"), dpi=600)
    plt.close(fig)
    print("fig1 ok: labels=%d overlap=%d outside=%d maxnodes=%d %s" % (
        len(placed), bad, out_ax, max(c[1] for c in chosen),
        sorted([(c[1], c[0]) for c in chosen], reverse=True)[:4]))


# ------------------------------------------------------------------ 图2 学段落点
LINKS = [
    ("PR.1.4—PR.7.2", 4, 4, "工具"),
    ("LA.5.4—PR.4.4", 1, 4, "工具"),
    ("NUM.7—PR.5.2", 4, 4, "工具"),
    ("LA.5.6—PR.4.4", 1, 4, "先修"),
    ("LA.5.1—MA.12.4", 1, 2, "同构"),
    ("MA.9.5—OPT.7", 2, 3, "推广"),
    ("PR.2.4—STO.3", 4, 5, "先修"),
    ("MA.7.3—NUM.6", 2, 4, "先修"),
]
REL_C = {"先修": "#B5473C", "工具": "#2F6DB5", "推广": "#4C8C4A", "同构": "#8A5FA8"}


def fig_timeline():
    fig, ax = plt.subplots(figsize=(3.15, 2.28), dpi=600)
    fig.subplots_adjust(left=0.218, right=0.988, top=0.845, bottom=0.171)
    y = np.arange(len(LINKS))[::-1]
    for yy, (lab, s0, s1, rel) in zip(y, LINKS):
        c = REL_C[rel]
        if s1 > s0:
            ax.annotate("", xy=(s1, yy), xytext=(s0, yy),
                        arrowprops=dict(arrowstyle="-|>", lw=1.0, color=c,
                                        shrinkA=0, shrinkB=0, mutation_scale=5))
        ax.plot([s0], [yy], marker="o", ms=3.0, mfc="white", mec=c, mew=0.85, zorder=4)
        if s1 - s0 <= 1:
            ax.plot([s1], [yy], marker="D", ms=3.2, mfc="white", mec=c, mew=0.85, zorder=5)
        else:
            ax.plot([s1], [yy], marker="o", ms=3.0, mfc="white", mec=c, mew=0.85, zorder=4)
    ax.set_yticks(y)
    ax.set_yticklabels([l for l, *_ in LINKS], fontsize=5.9)
    ax.set_xticks(range(1, 7))
    ax.set_xticklabels([str(i) for i in range(1, 7)], fontsize=6.2)
    ax.set_xlabel("开课学期", fontsize=6.4, labelpad=1.5)
    ax.set_xlim(0.5, 6.5)
    ax.set_ylim(-0.7, len(LINKS) - 0.3)
    ax.tick_params(axis="x", length=2.0, pad=1.5)
    ax.tick_params(axis="y", length=0, pad=2.5)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", lw=0.35, color="#EAEAEA", zorder=0)
    hs = [plt.Line2D([], [], color=REL_C[k], lw=1.0, label=k)
          for k in ("先修", "工具", "推广", "同构")]
    hs.append(plt.Line2D([], [], color="#777777", marker="D", ls="none", mfc="white",
                         mec="#777777", mew=0.8, ms=3.2, label="间隔≤1"))
    ax.legend(handles=hs, fontsize=5.4, frameon=False, ncol=5, loc="upper center",
              bbox_to_anchor=(0.5, 1.175), handlelength=1.0, handletextpad=0.28,
              columnspacing=0.85, borderaxespad=0.1)
    fig.savefig(os.path.join(OUT, "fig2_timeline.png"), dpi=600)
    plt.close(fig)
    print("fig2 ok")


# ------------------------------------------------------------------ 图3 逐案例
def fig_cases():
    rows = sorted(CASES, key=lambda r: -float(r["before"]))
    names = [r["case_id"] for r in rows]
    before = [float(r["before"]) for r in rows]
    after = [float(r["after"]) for r in rows]
    y = np.arange(len(rows))[::-1]

    fig, ax = plt.subplots(figsize=(3.15, 2.55), dpi=600)
    fig.subplots_adjust(left=0.135, right=0.975, top=0.975, bottom=0.175)
    ax.barh(y + 0.19, before, height=0.34, color="#B0BEC5", label="加边前")
    ax.barh(y - 0.19, after, height=0.34, color="#C62828", label="加边后")
    for yy, b, a in zip(y, before, after):
        ax.text(b + 0.08, yy + 0.19, "%.2f" % b, va="center", fontsize=4.4, color="#37474F")
        ax.text(a + 0.08, yy - 0.19, "%.2f" % a, va="center", fontsize=4.4, color="#8E1B1B")
    ax.axvline(5.2275, color="#546E7A", lw=0.6, ls=(0, (3, 2)))
    ax.axvline(3.9481, color="#C62828", lw=0.6, ls=(0, (3, 2)))
    ax.text(5.24, len(rows) - 0.25, "5.23", fontsize=4.4, color="#546E7A")
    ax.text(3.96, len(rows) - 0.25, "3.95", fontsize=4.4, color="#C62828")
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=4.8)
    ax.set_xlabel("平均拓扑距离（步）", fontsize=5.4)
    ax.set_xlim(0, 10.2)
    ax.tick_params(axis="x", labelsize=4.8, length=2, pad=1.5)
    ax.tick_params(axis="y", length=0, pad=2)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(fontsize=4.8, frameon=False, loc="lower right", handlelength=1.2,
              handletextpad=0.4, borderaxespad=0.2)
    fig.savefig(os.path.join(OUT, "fig3_cases.png"), dpi=600)
    plt.close(fig)
    print("fig3 ok")


# ------------------------------------------------------------------ 图4 预算
def fig_budget():
    J = [float(r["J"]) for r in BUDGET]
    k = list(range(len(J)))
    fig, ax = plt.subplots(figsize=(3.15, 2.10), dpi=600)
    fig.subplots_adjust(left=0.145, right=0.975, top=0.955, bottom=0.215)
    ax.plot(k, J, color="#2F6DB5", lw=1.0, marker="o", ms=2.3,
            mfc="white", mew=0.7, zorder=3)
    ax.axvline(8, color="#C62828", lw=0.6, ls=(0, (3, 2)), zorder=2)
    ax.plot([8], [3.9481], marker="o", ms=3.6, mfc="#C62828", mec="white",
            mew=0.7, zorder=4)
    ax.annotate("8 条（约 80 分钟）\n3.95（－24.5%）", xy=(8, 3.9481), xytext=(8.4, 4.62),
                fontsize=5.0, color="#8E1B1B",
                arrowprops=dict(arrowstyle="-", lw=0.55, color="#8E1B1B",
                                shrinkA=1, shrinkB=1))
    ax.annotate("14 条（约 140 分钟）\n3.81（－27.2%）", xy=(14, 3.8063), xytext=(9.2, 3.66),
                fontsize=5.0, color="#37474F",
                arrowprops=dict(arrowstyle="-", lw=0.55, color="#546E7A",
                                shrinkA=1, shrinkB=1))
    ax.set_xlabel("补充连接条数", fontsize=5.4)
    ax.set_ylabel("目标函数 J（步）", fontsize=5.4)
    ax.set_xlim(-0.6, 15.2)
    ax.set_ylim(3.60, 5.38)
    ax.set_xticks([0, 2, 4, 6, 8, 10, 12, 14])
    ax.tick_params(labelsize=4.8, length=2, pad=1.5)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", lw=0.4, color="#E0E0E0", zorder=0)
    fig.savefig(os.path.join(OUT, "fig4_budget.png"), dpi=600)
    plt.close(fig)
    print("fig4 ok")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    if which in ("all", "1"):
        fig_network()
    if which in ("all", "2"):
        fig_timeline()
    if which in ("all", "3"):
        fig_cases()
    if which in ("all", "4"):
        fig_budget()
    print("\nfigures written to %s" % OUT)
