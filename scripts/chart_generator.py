#!/usr/bin/env python3
"""
Chart Generator - 专业图表生成脚本
根据分析数据生成9种咨询级专业图表，统一配色与风格

用法:
    python chart_generator.py <chart_type> <data_json> [options]

图表类型:
    bar_line      - 柱形图+增长折线（双轴）
    pie           - 饼/环形图
    stacked_bar   - 堆叠百分比柱形图
    waterfall     - 瀑布/桥接图
    multi_panel   - 多面板小图（2x2网格）
    line_annotated- 带标注折线图
    horizontal_bar- 水平条形图（排名）
    radar         - 雷达/蛛网图
    scatter       - 四象限散点图
"""

import json
import sys
import os
import argparse
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path

# matplotlib 配置
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.patches import FancyBboxPatch
    import numpy as np
except ImportError as e:
    print("ERROR: Missing required dependencies.")
    print("Please install: pip install matplotlib numpy")
    print(f"Detail: {e}")
    sys.exit(1)


# =============================================================================
# 配色方案（咨询风格）
# =============================================================================
COLORS = {
    'primary': '#C00000',      # 深红色 - 主色强调
    'secondary': '#666666',    # 深灰色 - 辅助色
    'tertiary': '#999999',     # 中灰色 - 第三色
    'positive': '#2E8B8B',     # 青绿色 - 正向变化
    'negative': '#E74C3C',     # 珊瑚红 - 负向变化
    'background': '#F5F5F5',   # 浅灰色 - 背景
    'grid': '#CCCCCC',         # 浅灰色 - 网格线
    'series': [
        '#C00000', '#666666', '#2E8B8B',
        '#E8913A', '#4A90D9', '#999999',
        '#8E44AD', '#27AE60'
    ]
}

FONT_FAMILY = 'sans-serif'
plt.rcParams['font.family'] = FONT_FAMILY
plt.rcParams['axes.unicode_minus'] = False

# 尝试配置中文字体
import matplotlib.font_manager as fm

def setup_chinese_font():
    """配置中文字体支持"""
    # 常见中文字体列表（按优先级）
    chinese_fonts = [
        'Microsoft YaHei', 'SimHei', 'PingFang SC', 'Noto Sans SC',
        'Source Han Sans SC', 'WenQuanYi Micro Hei', 'AR PL UMing',
        'STHeiti', 'Heiti SC', 'Hiragino Sans GB', 'FZHei-B01',
        'FZLanTingHei-EB-GBK'
    ]

    # 使用 fontManager.ttflist 查找可用字体
    available_fonts = set(f.name for f in fm.fontManager.ttflist)

    for font in chinese_fonts:
        if font in available_fonts:
            # 直接修改 rcParams，将中文字体放在第一位
            current = list(plt.rcParams['font.sans-serif'])
            if font in current:
                current.remove(font)
            current.insert(0, font)
            plt.rcParams['font.sans-serif'] = current
            plt.rcParams['axes.unicode_minus'] = False
            return font

    return None

_chinese_font = setup_chinese_font()
if _chinese_font:
    print(f"Using Chinese font: {_chinese_font}")


# =============================================================================
# 图表基类
# =============================================================================
class BaseChart:
    """图表基类，提供统一的配置和保存逻辑"""

    def __init__(self, width: float = 14, height: float = 8, dpi: int = 200):
        self.width = width
        self.height = height
        self.dpi = dpi
        self.fig, self.ax = plt.subplots(figsize=(width / 2.54, height / 2.54), dpi=dpi)
        self._setup_style()

    def _setup_style(self):
        """设置统一风格"""
        self.fig.patch.set_facecolor('white')
        self.ax.set_facecolor('white')
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.spines['left'].set_color(COLORS['grid'])
        self.ax.spines['bottom'].set_color(COLORS['grid'])
        self.ax.tick_params(colors=COLORS['secondary'], labelsize=9)
        self.ax.grid(axis='y', color=COLORS['grid'], linewidth=0.5, alpha=0.7)

    def set_title(self, title: str, subtitle: str = ""):
        """设置标题"""
        if subtitle:
            self.ax.set_title(f"{title}\n{subtitle}", fontsize=11, fontweight='bold',
                            color=COLORS['primary'], loc='left', pad=15)
        else:
            self.ax.set_title(title, fontsize=11, fontweight='bold',
                            color=COLORS['primary'], loc='left', pad=15)

    def add_source(self, source: str, x: float = 0.0, y: float = -0.12):
        """添加数据来源"""
        import matplotlib.font_manager as fm
        # 使用当前配置的第一个字体
        font_name = plt.rcParams['font.sans-serif'][0] if plt.rcParams['font.sans-serif'] else 'sans-serif'
        fp = fm.FontProperties(family=font_name, size=8, style='italic')
        self.fig.text(x, y, f"资料来源：{source}", fontproperties=fp, color=COLORS['tertiary'],
                     ha='left')

    def save(self, output_path: str):
        """保存图表"""
        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)
        self.fig.savefig(output_path, dpi=self.dpi, bbox_inches='tight',
                        facecolor='white', edgecolor='none')
        plt.close(self.fig)
        print(f"图表已保存: {output_path}")


# =============================================================================
# 1. 柱形图 + 增长折线（双轴）
# =============================================================================
class BarLineChart(BaseChart):
    """柱形图 + 增长折线（双轴）"""

    def generate(self, data: Dict[str, Any]) -> str:
        """
        数据格式:
        {
            "title": "市场规模趋势",
            "x_labels": ["2020", "2021", "2022", "2023", "2024"],
            "bars": [100, 120, 150, 180, 220],
            "bar_label": "市场规模（亿元）",
            "line": [15, 20, 25, 20, 22],
            "line_label": "增长率（%）",
            "source": "艾瑞咨询；行业分析"
        }
        """
        x = np.arange(len(data['x_labels']))
        bars = data['bars']
        line = data['line']

        # 柱形图
        bar_width = 0.6
        bars_plot = self.ax.bar(x, bars, bar_width, color=COLORS['primary'], label=data.get('bar_label', ''))

        # 在柱形上标注数值
        for bar in bars_plot:
            height = bar.get_height()
            self.ax.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:,.0f}', ha='center', va='bottom', fontsize=9, color=COLORS['secondary'])

        # 折线图（右侧Y轴）
        ax2 = self.ax.twinx()
        ax2.plot(x, line, color=COLORS['secondary'], marker='o', linewidth=2,
                markersize=6, label=data.get('line_label', ''))
        ax2.spines['top'].set_visible(False)
        ax2.tick_params(colors=COLORS['secondary'], labelsize=9)
        ax2.set_ylabel(data.get('line_label', ''), color=COLORS['secondary'], fontsize=9)

        # 在折线点上标注百分比
        for i, v in enumerate(line):
            ax2.text(i, v, f'{v}%', ha='center', va='bottom', fontsize=8,
                    color=COLORS['secondary'], fontweight='bold')

        self.ax.set_xticks(x)
        self.ax.set_xticklabels(data['x_labels'], fontsize=9)
        self.ax.set_ylabel(data.get('bar_label', ''), color=COLORS['primary'], fontsize=9)
        self.set_title(data.get('title', '市场规模趋势'))
        self.add_source(data.get('source', ''))

        # 图例
        lines1, labels1 = self.ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        self.ax.legend(lines1 + lines2, labels1 + labels2, loc='upper left',
                      fontsize=8, frameon=False)

        return data.get('title', 'chart')


# =============================================================================
# 2. 饼/环形图
# =============================================================================
class PieChart(BaseChart):
    """饼/环形图"""

    def generate(self, data: Dict[str, Any]) -> str:
        """
        数据格式:
        {
            "title": "市场份额分布",
            "labels": ["企业A", "企业B", "企业C", "企业D", "其他"],
            "values": [35, 25, 20, 15, 5],
            "source": "艾瑞咨询；行业分析"
        }
        """
        labels = data['labels']
        values = data['values']
        colors = COLORS['series'][:len(labels)]

        # 环形图
        wedges, texts, autotexts = self.ax.pie(
            values, labels=labels, colors=colors, autopct='%1.1f%%',
            startangle=90, pctdistance=0.75,
            wedgeprops=dict(width=0.45, edgecolor='white', linewidth=1)
        )

        # 样式
        for text in texts:
            text.set_fontsize(9)
            text.set_color(COLORS['secondary'])
        for autotext in autotexts:
            autotext.set_fontsize(9)
            autotext.set_color('white')
            autotext.set_fontweight('bold')

        # 中心文字
        self.ax.text(0, 0, data.get('center_text', ''), ha='center', va='center',
                    fontsize=12, fontweight='bold', color=COLORS['primary'])

        self.set_title(data.get('title', '市场份额分布'))
        self.add_source(data.get('source', ''), y=-0.05)

        return data.get('title', 'chart')


# =============================================================================
# 3. 堆叠百分比柱形图
# =============================================================================
class StackedBarChart(BaseChart):
    """堆叠百分比柱形图 + CAGR 侧表"""

    def generate(self, data: Dict[str, Any]) -> str:
        """
        数据格式:
        {
            "title": "渠道份额演变",
            "x_labels": ["2020", "2021", "2022", "2023", "2024"],
            "segments": [
                {"name": "线上", "values": [30, 35, 40, 45, 50], "cagr": "10.5%"},
                {"name": "线下", "values": [70, 65, 60, 55, 50], "cagr": "-5.2%"}
            ],
            "source": "艾瑞咨询；行业分析"
        }
        """
        x = np.arange(len(data['x_labels']))
        segments = data['segments']
        colors = COLORS['series'][:len(segments)]

        # 计算百分比
        totals = np.array([sum(seg['values'][i] for seg in segments) for i in range(len(x))])

        bottom = np.zeros(len(x))
        for i, seg in enumerate(segments):
            values = np.array(seg['values'])
            pct = values / totals * 100
            self.ax.bar(x, pct, bottom=bottom, label=seg['name'], color=colors[i],
                       width=0.6, edgecolor='white', linewidth=0.5)

            # 在段内标注百分比
            for j, (b, p) in enumerate(zip(bottom, pct)):
                if p > 8:  # 只标注足够大的段
                    self.ax.text(j, b + p/2, f'{p:.1f}%', ha='center', va='center',
                                fontsize=8, color='white', fontweight='bold')

            bottom += pct

        self.ax.set_ylim(0, 100)
        self.ax.set_xticks(x)
        self.ax.set_xticklabels(data['x_labels'], fontsize=9)
        self.ax.set_ylabel('份额（%）', fontsize=9)
        self.set_title(data.get('title', '份额演变'))
        self.ax.legend(loc='upper left', bbox_to_anchor=(1.02, 1), fontsize=8, frameon=False)
        self.add_source(data.get('source', ''), x=0, y=-0.12)

        return data.get('title', 'chart')


# =============================================================================
# 4. 瀑布/桥接图
# =============================================================================
class WaterfallChart(BaseChart):
    """瀑布/桥接图"""

    def generate(self, data: Dict[str, Any]) -> str:
        """
        数据格式:
        {
            "title": "市场份额变化归因",
            "start_label": "起始份额",
            "start_value": 30,
            "items": [
                {"name": "新品发布", "value": 5},
                {"name": "渠道扩张", "value": 3},
                {"name": "竞争流失", "value": -4},
                {"name": "品牌下降", "value": -2}
            ],
            "end_label": "最终份额",
            "source": "艾瑞咨询；行业分析"
        }
        """
        items = data['items']
        start = data['start_value']

        # 计算累积值
        cumulative = [start]
        for item in items:
            cumulative.append(cumulative[-1] + item['value'])

        # 绘制
        n = len(items)
        x = np.arange(n + 1)
        labels = [data['start_label']] + [item['name'] for item in items]

        # 起始和结束柱
        self.ax.bar(0, start, color=COLORS['secondary'], width=0.6)
        self.ax.text(0, start, f'{start}%', ha='center', va='bottom', fontsize=9, fontweight='bold')

        # 变化柱
        for i, item in enumerate(items):
            idx = i + 1
            color = COLORS['positive'] if item['value'] > 0 else COLORS['negative']
            self.ax.bar(idx, item['value'], bottom=cumulative[i], color=color, width=0.6)

            # 连接线
            if i < n - 1:
                self.ax.plot([idx, idx+1], [cumulative[idx], cumulative[idx]],
                           color=COLORS['grid'], linewidth=1, linestyle='--')

            # 数值标签
            pos = cumulative[i] + item['value']/2
            self.ax.text(idx, pos, f'{item["value"]:+.1f}%', ha='center', va='center',
                        fontsize=8, color='white', fontweight='bold')

        self.ax.set_xticks(x)
        self.ax.set_xticklabels(labels, fontsize=8, rotation=30, ha='right')
        self.ax.axhline(y=0, color=COLORS['secondary'], linewidth=1)
        self.set_title(data.get('title', '变化归因'))
        self.add_source(data.get('source', ''))

        return data.get('title', 'chart')


# =============================================================================
# 5. 多面板小图（2x2网格）
# =============================================================================
class MultiPanelChart:
    """多面板小图（2x2网格）"""

    def __init__(self, dpi: int = 200):
        self.dpi = dpi
        self.fig, self.axes = plt.subplots(2, 2, figsize=(14 / 2.54, 10 / 2.54), dpi=dpi)
        self._setup_style()

    def _setup_style(self):
        self.fig.patch.set_facecolor('white')
        for ax in self.axes.flat:
            ax.set_facecolor('white')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.spines['left'].set_color(COLORS['grid'])
            ax.spines['bottom'].set_color(COLORS['grid'])
            ax.tick_params(colors=COLORS['secondary'], labelsize=8)
            ax.grid(axis='y', color=COLORS['grid'], linewidth=0.5, alpha=0.7)

    def generate(self, data: Dict[str, Any]) -> str:
        """
        数据格式:
        {
            "title": "各品类增长对比",
            "panels": [
                {"title": "品类A", "x_labels": ["Q1","Q2","Q3","Q4"], "values": [10,15,20,25]},
                {"title": "品类B", "x_labels": ["Q1","Q2","Q3","Q4"], "values": [8,12,14,18]},
                {"title": "品类C", "x_labels": ["Q1","Q2","Q3","Q4"], "values": [20,18,16,15]},
                {"title": "品类D", "x_labels": ["Q1","Q2","Q3","Q4"], "values": [5,8,12,20]}
            ],
            "source": "艾瑞咨询；行业分析"
        }
        """
        panels = data['panels']

        for idx, (ax, panel) in enumerate(zip(self.axes.flat, panels)):
            x = np.arange(len(panel['x_labels']))
            values = panel['values']

            # 找出最大值高亮
            max_idx = np.argmax(values)
            bar_colors = [COLORS['primary'] if i == max_idx else COLORS['tertiary'] for i in range(len(values))]

            ax.bar(x, values, color=bar_colors, width=0.6)
            ax.set_title(panel['title'], fontsize=9, fontweight='bold', color=COLORS['secondary'])
            ax.set_xticks(x)
            ax.set_xticklabels(panel['x_labels'], fontsize=8)

            # 标注数值
            for i, v in enumerate(values):
                ax.text(i, v, f'{v}', ha='center', va='bottom', fontsize=8)

        self.fig.suptitle(data.get('title', ''), fontsize=11, fontweight='bold',
                         color=COLORS['primary'], y=0.98)
        import matplotlib.font_manager as fm
        font_name = plt.rcParams['font.sans-serif'][0] if plt.rcParams['font.sans-serif'] else 'sans-serif'
        fp = fm.FontProperties(family=font_name, size=8, style='italic')
        self.fig.text(0.1, 0.02, f"资料来源：{data.get('source', '')}", fontproperties=fp,
                     color=COLORS['tertiary'])

        return data.get('title', 'chart')

    def save(self, output_path: str):
        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)
        self.fig.savefig(output_path, dpi=self.dpi, bbox_inches='tight',
                        facecolor='white', edgecolor='none')
        plt.close(self.fig)
        print(f"图表已保存: {output_path}")


# =============================================================================
# 6. 带标注折线图
# =============================================================================
class AnnotatedLineChart(BaseChart):
    """带标注折线图"""

    def generate(self, data: Dict[str, Any]) -> str:
        """
        数据格式:
        {
            "title": "用户规模增长趋势",
            "x_labels": ["2020","2021","2022","2023","2024"],
            "series": [
                {"name": "总用户", "values": [8,9,10,11,11.5], "color": "#CC0000"},
                {"name": "活跃用户", "values": [5,6,7,8,9], "color": "#666666"}
            ],
            "annotations": [
                {"x": "2022", "text": "政策发布", "y_offset": 0.5}
            ],
            "source": "艾瑞咨询；行业分析"
        }
        """
        x = np.arange(len(data['x_labels']))

        for series in data['series']:
            color = series.get('color', COLORS['primary'])
            linewidth = 2.5 if color == COLORS['primary'] else 1.5
            self.ax.plot(x, series['values'], color=color, marker='o', linewidth=linewidth,
                        markersize=5, label=series['name'])

        # 标注事件
        for ann in data.get('annotations', []):
            x_idx = data['x_labels'].index(ann['x'])
            y_val = max(s['values'][x_idx] for s in data['series']) + ann.get('y_offset', 0.5)
            self.ax.axvline(x=x_idx, color=COLORS['grid'], linewidth=1, linestyle='--', alpha=0.7)
            self.ax.text(x_idx, y_val, ann['text'], fontsize=8, ha='center',
                        bbox=dict(boxstyle='round,pad=0.3', facecolor='white',
                                 edgecolor=COLORS['grid'], alpha=0.9))

        self.ax.set_xticks(x)
        self.ax.set_xticklabels(data['x_labels'], fontsize=9)
        self.set_title(data.get('title', '趋势分析'))
        self.ax.legend(loc='upper left', fontsize=8, frameon=False)
        self.add_source(data.get('source', ''))

        return data.get('title', 'chart')


# =============================================================================
# 7. 水平条形图（排名）
# =============================================================================
class HorizontalBarChart(BaseChart):
    """水平条形图（排名）"""

    def generate(self, data: Dict[str, Any]) -> str:
        """
        数据格式:
        {
            "title": "App MAU排名",
            "items": [
                {"name": "App A", "value": 500},
                {"name": "App B", "value": 420},
                {"name": "App C", "value": 380},
                {"name": "App D", "value": 300},
                {"name": "App E", "value": 250}
            ],
            "source": "艾瑞咨询；行业分析"
        }
        """
        items = sorted(data['items'], key=lambda x: x['value'], reverse=True)
        names = [item['name'] for item in items]
        values = [item['value'] for item in items]
        y = np.arange(len(names))

        # 第一名高亮
        colors = [COLORS['primary']] + [COLORS['tertiary']] * (len(names) - 1)

        self.ax.barh(y, values, color=colors, height=0.6)
        self.ax.set_yticks(y)
        self.ax.set_yticklabels(names, fontsize=9)
        self.ax.invert_yaxis()

        # 数值标签
        for i, v in enumerate(values):
            self.ax.text(v, i, f' {v:,.0f}', ha='left', va='center', fontsize=9, fontweight='bold')

        self.set_title(data.get('title', '排名分析'))
        self.add_source(data.get('source', ''))

        return data.get('title', 'chart')


# =============================================================================
# 8. 雷达/蛛网图
# =============================================================================
class RadarChart:
    """雷达/蛛网图"""

    def __init__(self, dpi: int = 200):
        self.dpi = dpi
        self.fig, self.ax = plt.subplots(figsize=(10 / 2.54, 10 / 2.54), dpi=dpi,
                                         subplot_kw=dict(projection='polar'))
        self._setup_style()

    def _setup_style(self):
        self.fig.patch.set_facecolor('white')
        self.ax.set_facecolor('white')
        self.ax.spines['polar'].set_color(COLORS['grid'])
        self.ax.tick_params(colors=COLORS['secondary'], labelsize=9)

    def generate(self, data: Dict[str, Any]) -> str:
        """
        数据格式:
        {
            "title": "品牌竞争力对比",
            "dimensions": ["品牌认知", "产品实力", "渠道覆盖", "价格竞争力", "营销效率", "增长动能"],
            "series": [
                {"name": "品牌A", "values": [90, 85, 70, 80, 75, 95]},
                {"name": "品牌B", "values": [80, 90, 85, 70, 85, 80]}
            ],
            "source": "艾瑞咨询；行业分析"
        }
        """
        dimensions = data['dimensions']
        N = len(dimensions)
        angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
        angles += angles[:1]  # 闭合

        for i, series in enumerate(data['series']):
            values = series['values'] + series['values'][:1]
            color = COLORS['series'][i % len(COLORS['series'])]
            self.ax.plot(angles, values, 'o-', linewidth=2, color=color, label=series['name'])
            self.ax.fill(angles, values, alpha=0.15, color=color)

        self.ax.set_xticks(angles[:-1])
        self.ax.set_xticklabels(dimensions, fontsize=9)
        self.ax.set_ylim(0, 100)
        self.ax.set_title(data.get('title', '竞争力对比'), fontsize=11, fontweight='bold',
                         color=COLORS['primary'], pad=20)
        self.ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=8, frameon=False)

        import matplotlib.font_manager as fm
        font_name = plt.rcParams['font.sans-serif'][0] if plt.rcParams['font.sans-serif'] else 'sans-serif'
        fp = fm.FontProperties(family=font_name, size=8, style='italic')
        self.fig.text(0.1, 0.02, f"资料来源：{data.get('source', '')}", fontproperties=fp,
                     color=COLORS['tertiary'])

        return data.get('title', 'chart')

    def save(self, output_path: str):
        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)
        self.fig.savefig(output_path, dpi=self.dpi, bbox_inches='tight',
                        facecolor='white', edgecolor='none')
        plt.close(self.fig)
        print(f"图表已保存: {output_path}")


# =============================================================================
# 9. 四象限散点图
# =============================================================================
class ScatterChart(BaseChart):
    """四象限散点图"""

    def generate(self, data: Dict[str, Any]) -> str:
        """
        数据格式:
        {
            "title": "品类定位矩阵",
            "x_label": "增长率（%）",
            "y_label": "市场份额变化（pp）",
            "x_mid": 15,
            "y_mid": 0,
            "points": [
                {"name": "品类A", "x": 25, "y": 5, "size": 300, "group": "A"},
                {"name": "品类B", "x": 10, "y": -3, "size": 200, "group": "B"}
            ],
            "quadrant_labels": ["明星", "问题", "现金牛", "瘦狗"],
            "source": "艾瑞咨询；行业分析"
        }
        """
        x_vals = [p['x'] for p in data['points']]
        y_vals = [p['y'] for p in data['points']]
        sizes = [p.get('size', 100) for p in data['points']]

        # 按分组着色
        groups = list(set(p.get('group', 'default') for p in data['points']))
        group_colors = {g: COLORS['series'][i % len(COLORS['series'])] for i, g in enumerate(groups)}

        for p in data['points']:
            color = group_colors.get(p.get('group', 'default'), COLORS['primary'])
            self.ax.scatter(p['x'], p['y'], s=p.get('size', 100), color=color, alpha=0.7, edgecolors='white')
            self.ax.annotate(p['name'], (p['x'], p['y']), fontsize=8, ha='center',
                           xytext=(5, 5), textcoords='offset points')

        # 象限分割线
        x_mid = data.get('x_mid', np.median(x_vals))
        y_mid = data.get('y_mid', np.median(y_vals))
        self.ax.axvline(x=x_mid, color=COLORS['grid'], linewidth=1, linestyle='--')
        self.ax.axhline(y=y_mid, color=COLORS['grid'], linewidth=1, linestyle='--')

        # 象限标签
        labels = data.get('quadrant_labels', ['Q1', 'Q2', 'Q3', 'Q4'])
        xlim = self.ax.get_xlim()
        ylim = self.ax.get_ylim()
        self.ax.text(xlim[1]*0.95, ylim[1]*0.95, labels[0], fontsize=10, fontweight='bold',
                    color=COLORS['tertiary'], ha='right', va='top')
        self.ax.text(xlim[0]*0.95, ylim[1]*0.95, labels[1], fontsize=10, fontweight='bold',
                    color=COLORS['tertiary'], ha='left', va='top')
        self.ax.text(xlim[1]*0.95, ylim[0]*0.95, labels[2], fontsize=10, fontweight='bold',
                    color=COLORS['tertiary'], ha='right', va='bottom')
        self.ax.text(xlim[0]*0.95, ylim[0]*0.95, labels[3], fontsize=10, fontweight='bold',
                    color=COLORS['tertiary'], ha='left', va='bottom')

        self.ax.set_xlabel(data.get('x_label', ''), fontsize=9)
        self.ax.set_ylabel(data.get('y_label', ''), fontsize=9)
        self.set_title(data.get('title', '定位矩阵'))
        self.add_source(data.get('source', ''))

        return data.get('title', 'chart')


# =============================================================================
# 图表工厂
# =============================================================================
CHART_TYPES = {
    'bar_line': BarLineChart,
    'pie': PieChart,
    'stacked_bar': StackedBarChart,
    'waterfall': WaterfallChart,
    'multi_panel': MultiPanelChart,
    'line_annotated': AnnotatedLineChart,
    'horizontal_bar': HorizontalBarChart,
    'radar': RadarChart,
    'scatter': ScatterChart,
}


def generate_chart(chart_type: str, data: Dict[str, Any], output_path: str) -> str:
    """
    生成指定类型的图表

    Args:
        chart_type: 图表类型
        data: 图表数据
        output_path: 输出路径

    Returns:
        生成的图表标题
    """
    if chart_type not in CHART_TYPES:
        raise ValueError(f"不支持的图表类型: {chart_type}. 支持: {list(CHART_TYPES.keys())}")

    chart_class = CHART_TYPES[chart_type]
    chart = chart_class()
    title = chart.generate(data)
    chart.save(output_path)
    return title


def main():
    parser = argparse.ArgumentParser(description='专业图表生成器')
    parser.add_argument('chart_type', choices=list(CHART_TYPES.keys()),
                       help='图表类型')
    parser.add_argument('data', help='图表数据（JSON字符串或文件路径）')
    parser.add_argument('-o', '--output', default='chart.png', help='输出文件路径')
    parser.add_argument('--dpi', type=int, default=200, help='DPI分辨率')

    args = parser.parse_args()

    # 解析数据
    if os.path.isfile(args.data):
        with open(args.data, 'r', encoding='utf-8') as f:
            data = json.load(f)
    else:
        data = json.loads(args.data)

    # 生成图表
    title = generate_chart(args.chart_type, data, args.output)
    print(f"✅ 图表生成完成: {title}")


if __name__ == '__main__':
    main()
