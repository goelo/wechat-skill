# 微信公众号自动化创作流程

用 AI + 脚本从选题到推草稿箱的完整流水线。基于 OpenClaw skill 架构，可独立使用或集成到任何 AI agent 框架。

## 流程概览

```
素材采集 → 角度差分析 → 写初稿 → AI 审核 → 人工审核 → 推草稿箱
```

**核心原则：图先于文。** 先找图，用图决定写什么、怎么写。

## 文件结构

```
wechat-pipeline/
├── SKILL.md                      # 完整流程文档（OpenClaw skill 格式）
├── README.md                     # 本文件
├── scripts/
│   └── ai_checker.py             # AI 特征扫描工具
├── tools/
│   ├── chart_gen.py              # 数据图表生成器
│   └── infographic_gen.py        # 信息图生成器
├── stage4_publish_wechat.py      # Markdown → HTML → 草稿箱
└── output/                       # 文章输出目录
    └── <slug>/
        ├── materials-combined.json
        ├── images/
        ├── draft.md
        └── draft.wechat.html
```

## 快速开始

### 1. 安装依赖

```bash
pip install md2wechat-legacy  # Markdown → 微信 HTML 转换
pip install matplotlib pillow # 图表生成（chart_gen / infographic_gen）
```

### 2. 配置公众号 API

`md2wechat-legacy` 需要微信公众号 AppID 和 AppSecret：

```bash
md2wechat-legacy configure
# 按提示输入 AppID、AppSecret
```

### 3. 使用流程

详见 [SKILL.md](SKILL.md)，这里是精简版：

**Step 1 — 素材采集**
- 从多路素材源搜索文章、下载配图
- 生成 `materials-combined.json`
- 排列 image_storyline（图序）

**Step 2 — 角度差分析**
- 搜同话题已有文章
- 找共识区（不写）和缺口区（要写）
- 输出 3 个独特角度，用户选一个

**Step 3 — 写初稿**
- 按选定角度写 `draft.md`
- 1000-1200 汉字
- 图文交替，不连续出图

**Step 4 — AI 审核**
```bash
python3 scripts/ai_checker.py output/<slug>/draft.md
```
修到 0 处命中才通过。

**Step 5 — 人工审核**
- 展示全文 + 配图给用户确认

**Step 6 — 推草稿箱**
```bash
python3 stage4_publish_wechat.py output/<slug>/draft.md --sync --author "你的名字"
```

## 工具说明

### ai_checker.py — AI 特征扫描

扫描文章中的 AI 生成痕迹（套路化表达、模板句式），输出命中行号和修复建议。

规则列表在文件顶部的 `AI_RULES` 数组，可以根据自己的写作风格增删。

```bash
python3 scripts/ai_checker.py output/my-article/draft.md
```

### chart_gen.py — 数据图表生成

生成暗色主题的数据图表（bar / line / grouped_bar / comparison / horizontal_bar）。

```bash
python3 tools/chart_gen.py '{"type":"bar","title":"融资历史","categories":["A","B","C"],"series":[{"name":"金额","values":[100,200,300],"color":"#00d4aa"}],"unit":"亿美元"}' chart.png
```

### infographic_gen.py — 信息图生成

生成暗色风格的信息图（table / stat_card / rank_list / highlight_block）。

```bash
# 表格
python3 tools/infographic_gen.py '{"type":"table","title":"对比","headers":["项目","A","B"],"rows":[["速度","快","慢"]]}' table.png

# 数字卡片
python3 tools/infographic_gen.py '{"type":"highlight_block","blocks":[{"label":"用户数","value":"9亿","unit":"","color":"#00d4aa"}]}' card.png
```

### stage4_publish_wechat.py — 推草稿箱

将 Markdown 转为微信公众号 HTML，并可选推送到草稿箱。

```bash
# 仅转换 HTML
python3 stage4_publish_wechat.py draft.md

# 转 HTML + 推草稿箱
python3 stage4_publish_wechat.py draft.md --sync --author "名字"

# 指定封面图
python3 stage4_publish_wechat.py draft.md --sync --cover cover.jpg
```

## 自定义

| 内容 | 位置 | 说明 |
|------|------|------|
| 作者名 | `--author` 参数 | 默认"作者" |
| 尾注 | `draft.md` 最后一段 | 自定义关注引导语 |
| 素材源 | SKILL.md Step 1 | 按领域调整搜索平台 |
| 稿型骨架 | SKILL.md Step 3.3 | 可增删文章类型 |
| AI 审核规则 | `scripts/ai_checker.py` AI_RULES | 按写作风格增删 |
| 图表配色 | `tools/chart_gen.py` PALETTES | 可自定义色板 |

## 注意事项

- 目录名不能用中文（图片路径会出问题）
- 封面图尺寸：900 × 383 px
- 正文图统一宽 1080px，高度不超过 1350px
- 禁止连续两张图片（每张图前后至少 1 段文字）
- 正文不要用 Markdown 表格（微信渲染会错乱）
- 每次运行 stage4 会重新生成 HTML，不要手动改 `.wechat.html`

## License

MIT
