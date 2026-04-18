#!/usr/bin/env python3
"""
chart_gen.py — 公众号数据图表生成器 v3

输入 JSON 配置，输出 1080 宽暗色主题图表 PNG（2x 分辨率，适配手机）。
支持：bar, line, grouped_bar, comparison, horizontal_bar

新增 v3：
- 2x 分辨率导出（dpi=200）
- 字体全面放大（标题24、标签14、数值13）
- 来源标注（source 字段）
- 统一中文单位格式

用法：
  python3 tools/chart_gen.py '{"type":"bar","title":"融资历史","source":"数据来源：公开信息","categories":[...],"series":[...],"unit":"亿美元"}' output.png
"""

import json, sys, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# ---- 中文字体 ----
FONT_PATH = None
for candidate in [
    '/System/Library/Fonts/STHeiti Medium.ttc',
    '/System/Library/Fonts/Hiragino Sans GB.ttc',
    '/System/Library/Fonts/STHeiti Light.ttc',
    '/System/Library/Fonts/Supplemental/Songti.ttc',
    '/Library/Fonts/Arial Unicode.ttf',
]:
    if os.path.exists(candidate):
        FONT_PATH = candidate
        break

def fp(size=16):
    if FONT_PATH:
        return fm.FontProperties(fname=FONT_PATH, size=size)
    return fm.FontProperties(size=size)

def fp_bold(size=16):
    if FONT_PATH:
        return fm.FontProperties(fname=FONT_PATH, size=size, weight='bold')
    return fm.FontProperties(size=size, weight='bold')

DARK_BG = '#1a1a2e'
DARK_TEXT = '#e0e0e0'
DARK_GRID = '#2a2a4a'
DARK_SUBTEXT = '#8888aa'
WHITE = '#ffffff'

PALETTES = {
    'default': ['#00d4aa', '#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#ffeaa7', '#dfe6e9', '#fd79a8'],
    'finance': ['#00d4aa', '#ff6b6b', '#ffd93d', '#6c5ce7', '#a8e6cf', '#ff8a5c', '#ea8685', '#78e08f'],
    'tech': ['#00f5ff', '#ff0080', '#7b2ff7', '#00ff88', '#ffcc00', '#ff4444', '#4488ff', '#ff8844'],
}

def make_chart(config: dict, output_path: str):
    chart_type = config.get('type', 'bar')
    title = config.get('title', '')
    subtitle = config.get('subtitle', '')
    source = config.get('source', '')
    categories = config.get('categories', [])
    series = config.get('series', [])
    unit = config.get('unit', '')
    width = config.get('width', 1080)
    height = config.get('height', 810)
    palette_name = config.get('palette', 'default')
    palette = PALETTES.get(palette_name, PALETTES['default'])

    if not categories or not series:
        raise ValueError("需要 categories 和 series")

    dpi = 200  # v3: 2x 分辨率
    fig_w = width / dpi
    fig_h = height / dpi
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), facecolor=DARK_BG)
    ax.set_facecolor(DARK_BG)

    n = len(categories)
    x = np.arange(n)

    if chart_type == 'bar':
        color = series[0].get('color', palette[0])
        bars = ax.bar(x, series[0]['values'], color=color, width=0.6, edgecolor='none', zorder=3)
        vals = series[0]['values']
        for bar, val in zip(bars, vals):
            label = f'{val}{unit}' if unit else str(val)
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(vals)*0.02,
                    label, ha='center', va='bottom', fontproperties=fp_bold(13), color=DARK_TEXT)
        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontproperties=fp(14), color=DARK_SUBTEXT)

    elif chart_type == 'horizontal_bar':
        color = series[0].get('color', palette[0])
        bars = ax.barh(x, series[0]['values'], color=color, height=0.6, edgecolor='none', zorder=3)
        vals = series[0]['values']
        for bar, val in zip(bars, vals):
            label = f'{val}{unit}' if unit else str(val)
            ax.text(bar.get_width() + max(vals)*0.02, bar.get_y() + bar.get_height()/2,
                    label, ha='left', va='center', fontproperties=fp_bold(13), color=DARK_TEXT)
        ax.set_yticks(x)
        ax.set_yticklabels(categories, fontproperties=fp(14), color=DARK_SUBTEXT)
        ax.invert_yaxis()

    elif chart_type == 'line':
        for i, s in enumerate(series):
            color = s.get('color', palette[i % len(palette)])
            ax.plot(x, s['values'], color=color, linewidth=2.5, marker='o', markersize=8,
                    markerfacecolor=color, markeredgecolor=DARK_BG, markeredgewidth=2, zorder=3)
            if s['values']:
                label = f'{s["values"][-1]}{unit}' if unit else str(s["values"][-1])
                ax.text(x[-1], s['values'][-1], label,
                        ha='left', va='center', fontproperties=fp_bold(13), color=color,
                        xytext=(8, 0), textcoords='offset points')
        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontproperties=fp(14), color=DARK_SUBTEXT)
        if len(series) > 1:
            legend = ax.legend([s['name'] for s in series], loc='upper left',
                               facecolor=DARK_BG, edgecolor=DARK_GRID, fontsize=12)
            for text in legend.get_texts():
                text.set_fontproperties(fp(13))
                text.set_color(DARK_TEXT)

    elif chart_type == 'grouped_bar':
        k = len(series)
        bar_w = 0.7 / k
        for i, s in enumerate(series):
            color = s.get('color', palette[i % len(palette)])
            offset = (i - (k-1)/2) * bar_w
            ax.bar(x + offset, s['values'], color=color, width=bar_w,
                   edgecolor='none', label=s['name'], zorder=3)
        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontproperties=fp(14), color=DARK_SUBTEXT)
        legend = ax.legend(loc='upper left', facecolor=DARK_BG, edgecolor=DARK_GRID)
        for text in legend.get_texts():
            text.set_fontproperties(fp(13))
            text.set_color(DARK_TEXT)

    elif chart_type == 'comparison':
        if len(series) != 2:
            raise ValueError("comparison 类型需要恰好 2 个 series")
        bar_w = 0.35
        for i, s in enumerate(series):
            color = s.get('color', palette[i % len(palette)])
            ax.bar(x + (-1 if i == 0 else 1) * bar_w/2, s['values'], color=color, width=bar_w,
                   edgecolor='none', label=s['name'], zorder=3)
        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontproperties=fp(14), color=DARK_SUBTEXT)
        legend = ax.legend(loc='upper left', facecolor=DARK_BG, edgecolor=DARK_GRID)
        for text in legend.get_texts():
            text.set_fontproperties(fp(13))
            text.set_color(DARK_TEXT)

    # 标题（v3: 放大）
    if title:
        ax.set_title(title, fontproperties=fp_bold(22), pad=20, color=WHITE, loc='left')
    if subtitle:
        ax.text(0, 1.03, subtitle, transform=ax.transAxes, fontproperties=fp(14), color=DARK_SUBTEXT)

    # 来源标注（v3 新增）
    if source:
        fig.text(0.98, 0.02, source, fontproperties=fp(10), color=DARK_SUBTEXT,
                 ha='right', va='bottom', alpha=0.7)

    # 单位标注（v3 新增）
    if unit and chart_type not in ['horizontal_bar']:
        ax.set_ylabel(f'单位：{unit}', fontproperties=fp(12), color=DARK_SUBTEXT, labelpad=10)

    # 网格 + 样式
    ax.grid(axis='y', color=DARK_GRID, alpha=0.3, zorder=0)
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_color(DARK_GRID)
    ax.spines['left'].set_color(DARK_GRID)
    ax.tick_params(colors=DARK_SUBTEXT, labelsize=12)

    plt.tight_layout()
    fig.savefig(output_path, dpi=dpi, bbox_inches='tight', facecolor=DARK_BG, edgecolor='none', pad_inches=0.3)
    plt.close(fig)
    print(f"Chart saved: {output_path} ({os.path.getsize(output_path)//1024}KB)")

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    config = json.loads(sys.argv[1]) if sys.argv[1].startswith('{') else json.load(open(sys.argv[1]))
    make_chart(config, sys.argv[2])
