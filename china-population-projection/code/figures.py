# -*- coding: utf-8 -*-
"""绘制论文图表（matplotlib，300 dpi）。"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "output")
FIG = os.path.join(BASE, "figures")
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({
    "font.family": "SimHei",
    "font.size": 9,
    "axes.unicode_minus": False,
    "axes.linewidth": 0.8,
    "axes.edgecolor": "#333333",
    "xtick.direction": "in",
    "ytick.direction": "in",
    "legend.frameon": False,
    "figure.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.05,
})

C_NAVY = "#1f4e79"
C_RED = "#c00000"
C_GRAY = "#7f7f7f"
C_BLUE = "#2e75b6"
C_GREEN = "#548235"
C_GOLD = "#bf9000"


def save(fig, name):
    path = os.path.join(FIG, name)
    fig.savefig(path, dpi=300)
    plt.close(fig)
    print("saved", path)


# ----------------------------------------------------------------------
# 图1 总量与出生、死亡
# ----------------------------------------------------------------------
def fig1():
    df = pd.read_csv(os.path.join(DATA, "china_population_1980_2024.csv"))
    d = df.dropna(subset=["births"])
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.1))

    ax = axs[0]
    ax.plot(df.year, df.total / 1e4, color=C_NAVY, lw=1.8)
    ax.set_xlabel("年份")
    ax.set_ylabel("年末总人口 / 亿人")
    ax.set_xlim(1980, 2025)
    ax.set_ylim(9.5, 14.5)
    ax.grid(axis="y", ls=":", lw=0.6, color="#cccccc")
    peak = df.loc[df.total.idxmax()]
    ax.annotate(f"2021年峰值 {peak.total/1e4:.3f}亿",
                xy=(peak.year, peak.total / 1e4),
                xytext=(1997, 14.33), fontsize=8,
                arrowprops=dict(arrowstyle="->", lw=0.7, color=C_RED))
    ax.axvline(2020, color=C_RED, ls="--", lw=0.8)
    ax.text(2020.3, 9.8, "七普口径", color=C_RED, fontsize=7.5)
    ax.set_title("(a) 年末总人口", fontsize=9.5, loc="left")

    ax = axs[1]
    ax.plot(d.year, d.births, color=C_RED, lw=1.6, marker="o", ms=2.5,
            label="出生人口")
    ax.plot(d.year, d.deaths, color=C_NAVY, lw=1.6, marker="s", ms=2.5,
            label="死亡人口")
    ax.fill_between(d.year, d.births, d.deaths,
                    where=d.births >= d.deaths, color=C_GREEN, alpha=0.12)
    ax.fill_between(d.year, d.births, d.deaths,
                    where=d.births < d.deaths, color=C_GOLD, alpha=0.20)
    ax.axhline(0, color="#333333", lw=0.6)
    ax.set_xlabel("年份")
    ax.set_ylabel("人口 / 万人")
    ax.set_xlim(2000, 2025)
    ax.grid(axis="y", ls=":", lw=0.6, color="#cccccc")
    ax.legend(loc="lower left", fontsize=7.5, ncol=2)
    ax.set_title("(b) 出生与死亡人口", fontsize=9.5, loc="left")
    fig.tight_layout(w_pad=1.4)
    save(fig, "fig1_total_birth_death.png")


# ----------------------------------------------------------------------
# 图2 年龄结构
# ----------------------------------------------------------------------
def fig2():
    d = pd.read_csv(os.path.join(DATA, "age_structure_history.csv"))
    fig, ax = plt.subplots(figsize=(5.8, 3.3))
    ax.plot(d.year, d.child, color=C_RED, lw=1.6, marker="o", ms=3,
            label="0—14岁")
    ax.plot(d.year, d.work, color=C_NAVY, lw=1.6, marker="s", ms=3,
            label="15—64岁")
    ax.plot(d.year, d.old, color=C_GREEN, lw=1.6, marker="^", ms=3,
            label="65岁及以上")
    ax.axvline(2020, color=C_GRAY, ls="--", lw=0.8)
    ax.text(2020.3, 5.0, "七普", color=C_GRAY, fontsize=7.5)
    ax.set_xlabel("年份")
    ax.set_ylabel("占全国人口比重 / %")
    ax.set_xlim(1999, 2025)
    ax.set_ylim(0, 80)
    ax.grid(axis="y", ls=":", lw=0.6, color="#cccccc")
    ax.legend(loc="center right", fontsize=7.5)
    ax.annotate(f"2024年65+：{d.old.iloc[-1]:.1f}%",
                xy=(2024, d.old.iloc[-1]), xytext=(2003.5, 29),
                fontsize=7.5, color=C_GREEN,
                arrowprops=dict(arrowstyle="->", lw=0.7, color=C_GREEN))
    fig.tight_layout()
    save(fig, "fig2_age_structure.png")


# ----------------------------------------------------------------------
# 图3 模型对比
# ----------------------------------------------------------------------
def fig3():
    df = pd.read_csv(os.path.join(DATA, "china_population_1980_2024.csv"))
    lg = pd.read_csv(os.path.join(OUT, "logistic_fit.csv"))
    gm = pd.read_csv(os.path.join(OUT, "gm_fit.csv"))
    fx = pd.read_csv(os.path.join(OUT, "fixed_tfr_2021_2024.csv"))
    fig, ax = plt.subplots(figsize=(6.2, 3.5))
    ax.plot(df.year, df.total / 1e4, color="#222222", lw=2.2,
            label="实际值")
    ax.plot(lg.year, lg.logistic / 1e4, color=C_RED, lw=1.2, ls="--",
            label="Logistic")
    ax.plot(gm.year, gm.gm / 1e4, color=C_GREEN, lw=1.2, ls="-.",
            label="GM(1,1)")
    ax.plot([2020] + fx.year.tolist(), [141212 / 1e4] + (fx.total / 1e4).tolist(),
            color=C_BLUE, lw=1.6, marker="o", ms=3,
            label="Leslie（固定TFR）")
    ax.axvline(2020, color=C_GRAY, ls=":", lw=0.8)
    ax.set_xlim(2000, 2027)
    ax.set_ylim(12.4, 14.8)
    ax.set_xlabel("年份")
    ax.set_ylabel("总人口 / 亿人")
    ax.grid(axis="y", ls=":", lw=0.6, color="#cccccc")
    ax.legend(loc="upper left", fontsize=7.2, ncol=2)
    ax.set_title("三种模型对总人口的拟合与外推", fontsize=9.5)
    fig.tight_layout()
    save(fig, "fig3_model_compare.png")


# ----------------------------------------------------------------------
# 图4 情景预测与生育率路径
# ----------------------------------------------------------------------
def fig4():
    df = pd.read_csv(os.path.join(DATA, "china_population_1980_2024.csv"))
    scen = {k: pd.read_csv(os.path.join(OUT, f"projection_{k}.csv"))
            for k in ["low", "medium", "high"]}
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.2),
                            gridspec_kw={"width_ratios": [1.45, 1]})
    ax = axs[0]
    hist = df[df.year >= 2015]
    ax.plot(hist.year, hist.total / 1e4, color="#222222", lw=2.2,
            label="历史值")
    colors = {"low": C_GOLD, "medium": C_NAVY, "high": C_GREEN}
    names = {"low": "低方案", "medium": "中方案", "high": "高方案"}
    for k in ["low", "medium", "high"]:
        d = scen[k]
        ax.plot(d.year, d.total / 1e4, color=colors[k], lw=1.7,
                label=names[k])
        ax.annotate(f"{d.total.iloc[-1]/1e4:.2f}",
                    xy=(d.year.iloc[-1], d.total.iloc[-1] / 1e4),
                    xytext=(3, -2), textcoords="offset points",
                    fontsize=7.2, color=colors[k])
    ax.axvline(2024, color=C_GRAY, ls=":", lw=0.8)
    ax.set_xlim(2015, 2055)
    ax.set_ylim(11.3, 14.4)
    ax.set_xlabel("年份")
    ax.set_ylabel("总人口 / 亿人")
    ax.grid(axis="y", ls=":", lw=0.6, color="#cccccc")
    ax.legend(loc="upper right", fontsize=7.0, ncol=1)
    ax.set_title("(a) 2025—2050年总人口情景", fontsize=9.5, loc="left")

    ax = axs[1]
    h = np.arange(2025, 2051)
    paths = {"low": np.full_like(h, 0.90, dtype=float),
             "medium": np.minimum(1.10 + 0.008 * (h - 2025), 1.30),
             "high": np.minimum(1.35 + 0.0125 * (h - 2025), 1.65)}
    for k in ["low", "medium", "high"]:
        ax.plot(h, paths[k], color=colors[k], lw=1.6, label=names[k])
    ax.axhline(1.0, color=C_RED, ls="--", lw=0.8)
    ax.text(2026, 1.01, "更替水平以下", color=C_RED, fontsize=7)
    ax.set_xlim(2025, 2050)
    ax.set_ylim(0.8, 1.75)
    ax.set_xlabel("年份")
    ax.set_ylabel("总和生育率")
    ax.grid(axis="y", ls=":", lw=0.6, color="#cccccc")
    ax.legend(loc="upper left", fontsize=7.0)
    ax.set_title("(b) 生育率情景假设", fontsize=9.5, loc="left")
    fig.tight_layout(w_pad=1.4)
    save(fig, "fig4_scenarios.png")


# ----------------------------------------------------------------------
# 图5 人口金字塔
# ----------------------------------------------------------------------
def pyramid(ax, d, title):
    y = np.arange(len(d))
    ax.barh(y, -d.male, color=C_BLUE, height=0.72, label="男性")
    ax.barh(y, d.female, color=C_RED, height=0.72, alpha=0.85,
            label="女性")
    ax.axvline(0, color="#333333", lw=0.7)
    ax.set_yticks(y[::2])
    ax.set_yticklabels(d.group[::2], fontsize=6.5)
    ax.set_xlabel("人口 / 万人")
    ax.set_title(title, fontsize=9.5)
    ax.grid(axis="x", ls=":", lw=0.5, color="#cccccc")
    ax.set_xlim(-2100, 2100)
    ax.set_xticks(np.arange(-2000, 2001, 500))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{abs(v):.0f}"))
    ax.legend(loc="upper right", fontsize=6.8)


def fig5():
    d20 = pd.read_csv(os.path.join(OUT, "age_structure_2020.csv"))
    d50 = pd.read_csv(os.path.join(OUT, "age_structure_2050.csv"))
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 4.0), sharey=True)
    pyramid(axs[0], d20, "(a) 2020年")
    pyramid(axs[1], d50, "(b) 2050年中方案")
    axs[0].set_ylabel("年龄组 / 岁")
    fig.tight_layout(w_pad=0.8)
    save(fig, "fig5_pyramid.png")


# ----------------------------------------------------------------------
# 图6 老龄化指标
# ----------------------------------------------------------------------
def fig6():
    scen = {k: pd.read_csv(os.path.join(OUT, f"projection_{k}.csv"))
            for k in ["low", "medium", "high"]}
    colors = {"low": C_GOLD, "medium": C_NAVY, "high": C_GREEN}
    names = {"low": "低方案", "medium": "中方案", "high": "高方案"}
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0))
    for k in ["low", "medium", "high"]:
        d = scen[k]
        axs[0].plot(d.year, d.old_share, color=colors[k], lw=1.6,
                    label=names[k])
        axs[1].plot(d.year, d.dep_old, color=colors[k], lw=1.6,
                    label=names[k])
    axs[0].set_ylabel("65岁及以上人口占比 / %")
    axs[1].set_ylabel("老年抚养比 / %")
    for ax in axs:
        ax.set_xlabel("年份")
        ax.set_xlim(2025, 2050)
        ax.grid(axis="y", ls=":", lw=0.6, color="#cccccc")
        ax.legend(loc="upper left", fontsize=7)
    axs[0].set_title("(a) 老龄化水平", fontsize=9.5, loc="left")
    axs[1].set_title("(b) 老年抚养比", fontsize=9.5, loc="left")
    fig.tight_layout(w_pad=1.5)
    save(fig, "fig6_aging.png")


# ----------------------------------------------------------------------
# 图7 灵敏度
# ----------------------------------------------------------------------
def fig7():
    d = pd.read_csv(os.path.join(OUT, "sensitivity.csv"))
    d = d.sort_values("delta", key=lambda s: s.abs())
    fig, ax = plt.subplots(figsize=(5.6, 3.0))
    colors = [C_RED if v < 0 else C_NAVY for v in d.delta]
    ax.barh(np.arange(len(d)), d.delta, color=colors, height=0.62)
    ax.axvline(0, color="#333333", lw=0.8)
    ax.set_yticks(np.arange(len(d)))
    ax.set_yticklabels(d.factor, fontsize=7.5)
    ax.set_xlabel("2050年总人口相对基准的变动 / 万人")
    ax.grid(axis="x", ls=":", lw=0.6, color="#cccccc")
    for i, v in enumerate(d.delta):
        ax.text(v + (25 if v >= 0 else -25), i, f"{v:+.0f}",
                va="center", ha="left" if v >= 0 else "right", fontsize=6.8)
    ax.set_xlim(-2600, 2600)
    fig.tight_layout()
    save(fig, "fig7_sensitivity.png")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
    fig7()
