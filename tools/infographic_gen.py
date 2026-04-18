#!/usr/bin/env python3
"""
infographic_gen.py — 公众号暗色信息图/数据卡片生成器

输入 JSON 配置，输出 1080 宽暗色风格信息图 PNG。
支持：table（暗色表格）、stat_card（单数字卡）、rank_list（排行榜）、highlight_block（高亮数据块）

用法：
  python3 tools/infographic_gen.py config.json output.png

JSON schema (table):
{
  "type": "table",
  "title": "投资方明细",
  "headers": ["投资方", "金额"],
  "rows": [
    ["Amazon", "$500亿"],
    ["Nvidia", "$300亿"]
  ],
  "width": 1080,
  "height": 720,
  "highlight_rows": [0],  // 高亮行索引
  "highlight_col": 1      // 高亮列索引（通常放数字列）
}

JSON schema (stat_card):
{
  "type": "stat_card",
  "title": "月活用户",
  "value": "9亿",
  "subtitle": "即将突破10亿",
  "accent": "#00d4aa"
}

JSON schema (rank_list):
{
  "type": "rank_list",
  "title": "AI 模型能力排行",
  "items": [
    {"rank": 1, "name": "GPT-5.4", "score": "92.3%", "detail": "最强"},
    {"rank": 2, "name": "Claude Opus 4.6", "score": "87.4%", "detail": "亚军"}
  ]
}

JSON schema (highlight_block):
{
  "type": "highlight_block",
  "blocks": [
    {"label": "融资额", "value": "1220亿", "unit": "美元", "color": "#00d4aa"},
    {"label": "估值", "value": "8520亿", "unit": "美元", "color": "#ff6b6b"},
    {"label": "月收入", "value": "20亿", "unit": "美元", "color": "#ffd93d"}
  ],
  "title": "关键数字"
}
"""

import json, sys, os
from PIL import Image, ImageDraw, ImageFont

DARK_BG = '#1a1a2e'
DARK_CARD = '#16213e'
DARK_BORDER = '#2a2a4a'
DARK_TEXT = '#e0e0e0'
DARK_SUBTEXT = '#8888aa'
WHITE = '#ffffff'

def find_cjk_font(size=28):
    """v3: 增加 PingFang SC 优先、size 默认放大"""
    candidates = [
        '/System/Library/Fonts/PingFang.ttc',
        '/System/Library/Fonts/STHeiti Medium.ttc',
        '/System/Library/Fonts/Hiragino Sans GB.ttc',
        '/Library/Fonts/Arial Unicode.ttf',
    ]
    for f in candidates:
        if os.path.exists(f):
            try:
                return ImageFont.truetype(f, size)
            except:
                pass
    return ImageFont.load_default()

def hex_to_rgb(hex_color):
    h = hex_color.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def make_table(config: dict, output_path: str):
    title = config.get('title', '')
    headers = config.get('headers', [])
    rows = config.get('rows', [])
    source = config.get('source', '')
    width = config.get('width', 1080)
    highlight_rows = config.get('highlight_rows', [])
    highlight_col = config.get('highlight_col', -1)

    row_h = 72       # v3: 行高加大
    header_h = 60    # v3: 表头加高
    title_h = 70 if title else 0
    source_h = 40 if source else 0
    padding = 48     # v3: 内边距加大
    height = title_h + header_h + len(rows) * row_h + padding * 2 + source_h

    img = Image.new('RGB', (width, height), hex_to_rgb(DARK_BG))
    draw = ImageDraw.Draw(img)

    font_title = find_cjk_font(30)    # v3: 放大
    font_header = find_cjk_font(24)   # v3: 放大
    font_cell = find_cjk_font(22)     # v3: 放大
    font_cell_bold = find_cjk_font(24)  # v3: 放大
    font_source = find_cjk_font(16)

    y = padding

    # 标题
    if title:
        draw.text((padding, y), title, fill=hex_to_rgb(WHITE), font=font_title)
        y += title_h

    # 表头背景
    draw.rectangle([0, y, width, y + header_h], fill=hex_to_rgb(DARK_CARD))
    draw.line([(0, y + header_h), (width, y + header_h)], fill=hex_to_rgb(DARK_BORDER), width=1)

    # 表头文字
    n_cols = len(headers)
    col_w = (width - padding * 2) / n_cols
    for i, h in enumerate(headers):
        x = padding + i * col_w + col_w / 2
        bbox = draw.textbbox((0, 0), h, font=font_header)
        tw = bbox[2] - bbox[0]
        draw.text((x - tw / 2, y + (header_h - (bbox[3] - bbox[1])) / 2), h, fill=hex_to_rgb(DARK_SUBTEXT), font=font_header)
    y += header_h

    # 数据行
    for ri, row in enumerate(rows):
        # 行背景（交替）
        if ri in highlight_rows:
            draw.rectangle([0, y, width, y + row_h], fill=hex_to_rgb('#1a2744'))
        elif ri % 2 == 1:
            draw.rectangle([0, y, width, y + row_h], fill=hex_to_rgb('#161630'))
        # 底线
        draw.line([(padding, y + row_h), (width - padding, y + row_h)], fill=hex_to_rgb(DARK_BORDER), width=1)

        for ci, cell in enumerate(row):
            x = padding + ci * col_w + col_w / 2
            is_highlight = (ci == highlight_col)
            fnt = font_cell_bold if is_highlight else font_cell
            color = WHITE if is_highlight else DARK_TEXT
            bbox = draw.textbbox((0, 0), str(cell), font=fnt)
            tw = bbox[2] - bbox[0]
            draw.text((x - tw / 2, y + (row_h - (bbox[3] - bbox[1])) / 2), str(cell), fill=hex_to_rgb(color), font=fnt)
        y += row_h

    # v3: 来源标注
    if source:
        draw.text((width - padding - len(source) * 10, height - padding + 4), source,
                  fill=hex_to_rgb(DARK_SUBTEXT), font=font_source)

    img.save(output_path, 'PNG')
    print(f"Infographic saved: {output_path} ({os.path.getsize(output_path)//1024}KB)")

def make_stat_card(config: dict, output_path: str):
    title = config.get('title', '')
    value = config.get('value', '')
    subtitle = config.get('subtitle', '')
    accent = config.get('accent', '#00d4aa')
    width = config.get('width', 1080)
    height = config.get('height', 400)

    img = Image.new('RGB', (width, height), hex_to_rgb(DARK_BG))
    draw = ImageDraw.Draw(img)

    font_value = find_cjk_font(72)
    font_title = find_cjk_font(24)
    font_sub = find_cjk_font(20)

    # 左侧色条
    bar_w = 6
    draw.rectangle([40, 60, 40 + bar_w, height - 60], fill=hex_to_rgb(accent))

    # 标题
    draw.text((70, 70), title, fill=hex_to_rgb(DARK_SUBTEXT), font=font_title)

    # 大数字
    draw.text((70, 120), value, fill=hex_to_rgb(accent), font=font_value)

    # 副标题
    if subtitle:
        draw.text((70, height - 100), subtitle, fill=hex_to_rgb(DARK_SUBTEXT), font=font_sub)

    img.save(output_path, 'PNG')
    print(f"Stat card saved: {output_path} ({os.path.getsize(output_path)//1024}KB)")

def make_rank_list(config: dict, output_path: str):
    title = config.get('title', '')
    items = config.get('items', [])
    width = config.get('width', 1080)

    item_h = 64
    title_h = 60
    padding = 40
    height = title_h + len(items) * item_h + padding * 2

    img = Image.new('RGB', (width, height), hex_to_rgb(DARK_BG))
    draw = ImageDraw.Draw(img)

    font_title = find_cjk_font(24)
    font_rank = find_cjk_font(24)
    font_name = find_cjk_font(22)
    font_score = find_cjk_font(20)

    y = padding
    if title:
        draw.text((padding, y), title, fill=hex_to_rgb(WHITE), font=font_title)
        y += title_h

    medal_colors = ['#ffd700', '#c0c0c0', '#cd7f32']  # 金银铜

    for item in items:
        rank = item.get('rank', 0)
        name = item.get('name', '')
        score = item.get('score', '')
        detail = item.get('detail', '')

        # 排名颜色
        if rank <= 3:
            rank_color = hex_to_rgb(medal_colors[rank - 1])
        else:
            rank_color = hex_to_rgb(DARK_SUBTEXT)

        # 背景条（前三名更亮）
        if rank <= 3:
            draw.rectangle([padding, y + 4, width - padding, y + item_h - 4],
                          fill=hex_to_rgb(DARK_CARD))

        # 排名
        rank_text = f"#{rank}"
        draw.text((padding + 16, y + (item_h - 32) / 2), rank_text, fill=rank_color, font=font_rank)

        # 名字
        draw.text((padding + 80, y + (item_h - 32) / 2), name, fill=hex_to_rgb(WHITE), font=font_name)

        # 分数
        bbox = draw.textbbox((0, 0), score, font=font_score)
        tw = bbox[2] - bbox[0]
        draw.text((width - padding - tw - 16, y + (item_h - 28) / 2), score, fill=hex_to_rgb('#00d4aa'), font=font_score)

        # 细节（如果有）
        if detail:
            draw.text((padding + 80 + len(name) * 16 + 12, y + (item_h - 28) / 2), detail, fill=hex_to_rgb(DARK_SUBTEXT), font=font_score)

        y += item_h

    img.save(output_path, 'PNG')
    print(f"Rank list saved: {output_path} ({os.path.getsize(output_path)//1024}KB)")

def make_highlight_block(config: dict, output_path: str):
    title = config.get('title', '')
    blocks = config.get('blocks', [])
    width = config.get('width', 1080)
    height = config.get('height', 360)

    img = Image.new('RGB', (width, height), hex_to_rgb(DARK_BG))
    draw = ImageDraw.Draw(img)

    font_title = find_cjk_font(24)
    font_value = find_cjk_font(48)
    font_label = find_cjk_font(18)
    font_unit = find_cjk_font(20)

    # 根据内容自动算高度，不留白
    padding_top = 40
    title_h = 50 if title else 0
    content_h = 140
    padding_bottom = 40
    if config.get('height') is None:
        height = padding_top + title_h + content_h + padding_bottom

    img = Image.new('RGB', (width, height), hex_to_rgb(DARK_BG))
    draw = ImageDraw.Draw(img)

    y = padding_top
    if title:
        draw.text((40, y), title, fill=hex_to_rgb(WHITE), font=font_title)
        y += title_h

    n = len(blocks)
    block_w = (width - 80) / n

    # 垂直居中内容块
    content_area = height - y - padding_bottom
    label_y = y + (content_area - 110) / 2

    for i, b in enumerate(blocks):
        x = 40 + i * block_w + block_w / 2

        label = b.get('label', '')
        value = b.get('value', '')
        unit = b.get('unit', '')
        color = b.get('color', '#00d4aa')

        # 标签
        bbox = draw.textbbox((0, 0), label, font=font_label)
        tw = bbox[2] - bbox[0]
        draw.text((x - tw / 2, label_y), label, fill=hex_to_rgb(DARK_SUBTEXT), font=font_label)

        # 大数字
        bbox = draw.textbbox((0, 0), value, font=font_value)
        tw = bbox[2] - bbox[0]
        draw.text((x - tw / 2, label_y + 28), value, fill=hex_to_rgb(color), font=font_value)

        # 单位
        bbox = draw.textbbox((0, 0), unit, font=font_unit)
        tw = bbox[2] - bbox[0]
        draw.text((x - tw / 2, label_y + 100), unit, fill=hex_to_rgb(DARK_SUBTEXT), font=font_unit)

    img.save(output_path, 'PNG')
    print(f"Highlight block saved: {output_path} ({os.path.getsize(output_path)//1024}KB)")

GENERATORS = {
    'table': make_table,
    'stat_card': make_stat_card,
    'rank_list': make_rank_list,
    'highlight_block': make_highlight_block,
}

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    config = json.loads(sys.argv[1]) if sys.argv[1].startswith('{') else json.load(open(sys.argv[1]))
    gen_type = config.get('type', 'table')
    if gen_type not in GENERATORS:
        print(f"Unknown type: {gen_type}. Supported: {list(GENERATORS.keys())}")
        sys.exit(1)
    GENERATORS[gen_type](config, sys.argv[2])
