---
name: wechat-pipeline
description: "微信公众号自动化创作流程。从选题确认到草稿箱推送的完整流水线。触发：用户说「写公众号」「写X」「今天写什么」。"
---

# 微信公众号自动化创作流程

从选题确认到推草稿箱的 6 步闭环。所有内容生成由 AI 执行，脚本负责 HTML 转换和推草稿箱。

工作目录：`~/.openclaw/workspace/scripts/wechat-auto/`（可自定义）

---

## Quick Reference

| 步骤 | 执行者 | 产出 |
|------|--------|------|
| Step 1 素材采集 | Claude | `images/` + `materials-combined.json` |
| Step 2 角度差分析 | Claude | 3 个独特角度 → 用户选一个 → 写作指令 |
| Step 3 写初稿 | Claude | `output/<slug>/draft.md` |
| Step 4 AI 审核 | ai_checker.py | `draft.md` 扫描+修复，0 处 AI 特征才通过 |
| Step 5 审核 | 用户 | Claude 展示全文 + 图片，等用户确认「推」 |
| Step 6 转 HTML + 推草稿箱 | `stage4_publish_wechat.py --sync` | `draft.wechat.html` + 草稿箱 |

> **流程核心：图先于文。** 选题确定后先找图，用找到的图决定写什么、怎么写。

---

## Step 1 — 素材采集

选题确认后执行。

### 1.1 搜索素材源

从多路素材源搜索（可根据自己的领域调整）：

**国内平台（中文语境，优先搜）：**
1. **知乎** — 高赞回答里的数据图、对比图、信息图
2. **搜狗搜索** — 综合搜索结果，快速覆盖多家媒体报道
3. **搜狗微信搜一搜** — 同话题文章配图
4. **微博** — 热搜话题、KOL 转发、用户情绪
5. **科技媒体** — IT之家 / 量子位 / 36氪 等报道配图

**国际平台（英文源，补充用）：**
6. **X/Twitter** — 官方公告、行业 KOL 反应
7. **Reddit** — 相关 subreddit 社区讨论截图
8. **Hacker News** — 技术向讨论

**自制内容（兜底）：**
9. **自生成图表** — chart_gen.py / infographic_gen.py
10. **AI 插图** — 封面、氛围图、概念图

### 1.2 图片采集规则

**优先级：搜索下载 > AI 创作（AI 是兜底，不是首选）**

1. 根据选题全网搜索相关文章/报道/测评/博客
2. 打开搜索结果，下载文章内嵌的配图（保存原图）
3. 逐张检查图片内容和水印
4. 有水印的去水印（PIL 裁掉水印区域），去不了水印的放弃
5. 下载后逐张检查：确认无水印、内容相关、清晰度够
6. 实在搜不到相关图片，最后才用 AI 创作
7. **禁止浏览器截屏整个页面当配图**
8. **严禁自己用 HTML/CSS/代码生成信息图、架构图当配图**

**每张图下载后的必检流程：**
- ✅ **内容相关性**：这张图跟选题直接相关吗？
- ✅ **水印检查**：四角、底部、右侧是否有 logo/二维码/作者名？
- ✅ **清晰度**：图片分辨率够用吗？
- ✅ **来源标注**：记住每张图来自哪篇文章

**常见水印位置：**
- 量子位：右下角 logo（蓝色"量子位"文字）
- IT之家：底部来源标注
- 知乎专栏：右上角/底部"知乎"标识
- 微信公众号：底部二维码+公众号名

**禁止的行为：**
- ❌ 批量下载不逐张检查
- ❌ 只看文件大小就判断可用
- ❌ 水印裁剪后图片变形/内容缺失
- ❌ 从同一篇文章下载超过 3 张图 → 来源至少 3 个不同站点
- ❌ 正文用 Markdown 表格 → 微信编辑器渲染表格经常错乱，改用加粗列表（`- **项** — 说明`）

### 1.3 根据找到的图，确定内容框架

**铁律：先排图序，再写正文。**

列出所有找到的图，按 image_storyline 排序：
- 每张图配一段文字说明（这张图要说明什么？）
- 如果图不够、图质量差 → 重新评估选题

### 1.4 写 materials-combined.json

```json
{
  "topic_id": "选题唯一标识",
  "title": "选题标题",
  "url": "主要来源 URL",
  "chosen_angle": "切入角度",
  "why_now": "为什么今天写",
  "digest": "一段话摘要",
  "key_facts": [
    { "point": "核心事实", "evidence": "来源/数据", "confidence": "high|medium" }
  ],
  "what_it_means": ["对读者意味着什么（3条以内）"],
  "counterpoints": ["反驳/注意事项"],
  "title_candidates": [
    { "title": "标题候选1", "formula": "公式类型", "strategy": "策略" }
  ],
  "cover_prompt": "封面图描述",
  "image_storyline": [
    { "order": 1, "type": "cover_ai", "purpose": "开场：封面，吸引读者", "paired_section": "标题/开头" },
    { "order": 2, "type": "screenshot", "purpose": "证据：官方公告截图", "paired_section": "事件段" }
  ],
  "image_manifest": [
    { "file": "images/img-01.jpg", "source": "official", "type": "cover_ai", "caption": "" },
    { "file": "images/img-02.png", "source": "media", "type": "screenshot", "caption": "" }
  ]
}
```

### 1.5 图片类型武器库（8 种）

| 类型 | 代号 | 生成方式 | 适用场景 |
|------|------|---------|---------|
| AI 合成封面 | `cover_ai` | AI 生图 | 所有文章的封面 |
| 官方/媒体截图 | `screenshot` | browser / DOM 重构 | 证据、来源、公告 |
| 社媒反应截图 | `social` | X / Reddit / 评论区截图 | 社区情绪、用户反馈 |
| 数据图表 | `chart` | `tools/chart_gen.py` | 融资、增长、对比 |
| 信息图表格 | `infographic` | `tools/infographic_gen.py` | 投资明细、关键数字 |
| AI 氛围插画 | `illustration` | AI 生图 | 概念解释、情绪切换 |
| 产品 UI 截图 | `product_ui` | 产品页面截图 | 功能展示、教程说明 |
| 模型产出展示 | `showcase` | 模型生成效果 / 产品产出 | AI 产品测评 |

### 1.6 按文章类型规划图片

**A 模式（个人评论）：8-12 张**
**B 模式（事件驱动）：12-20 张**
**C 模式（媒体分析）：10-18 张**
**BC 模式（事件+分析）：15-25 张**
**D 模式（产品发布/测评）：20-40 张**

### 1.7 视觉多样性铁律

1. **连续 3 张以上同类型图 = 犯规**
2. **截图不能超过总图数的 50%**
3. **数据图表和信息图是刚需**（C/BC/D 模式必须有自制图表）

### 1.8 数据图表和信息图生成工具

**chart_gen.py** — 数据图表
```bash
python3 tools/chart_gen.py '{"type":"bar|line|grouped_bar|comparison|horizontal_bar","title":"标题","categories":[...],"series":[{"name":"系列名","values":[...],"color":"#00d4aa"}],"unit":"单位"}' output.png
```

**infographic_gen.py** — 信息图
```bash
# 表格
python3 tools/infographic_gen.py '{"type":"table","title":"标题","headers":["列1","列2"],"rows":[["a","b"]]}' output.png

# 关键数字卡
python3 tools/infographic_gen.py '{"type":"highlight_block","title":"标题","blocks":[{"label":"标签","value":"数值","unit":"单位","color":"#00d4aa"}]}' output.png

# 排行榜
python3 tools/infographic_gen.py '{"type":"rank_list","title":"标题","items":[{"rank":1,"name":"名称","score":"分数"}]}' output.png
```

### 1.9 截图尺寸标准

- **封面图：900 × 383 px**（约 2.35:1）
- **正文图统一宽度：1080 px**
- 正文高度档位：`1080×720` / `1080×810` / `1080×1080` / `1080×1350`
- **超过 1350 px 必拆图**

---

## Step 2 — 角度差分析

写稿前先找独特切入角度，避免跟已有文章撞车。

### 2.1 搜索同话题已发布文章

搜 3-5 篇同话题已有文章（公众号/知乎/头条/科技媒体），分析它们的切入角度。

### 2.2 识别共识区 vs 缺口区

- **共识区（不写）**：所有人都在说的点，比如"产品发布了""功能很强大"
- **缺口区（要写）**：别人没提到的角度

### 2.3 四个缺口挖掘问题

1. **谁受损？** — 这个变化让谁的既得利益被动摇了？
2. **下一步怎样？** — 逻辑链推到 6 个月后，会怎样？
3. **代价是什么？** — 表面利好背后，牺牲了什么？
4. **谁在撒谎？** — 官方叙事和实际体验之间，落差在哪？

### 2.4 输出 3 个角度

每个角度包含：
- 一句话概括角度
- 预期读者反应（好奇/愤怒/共鸣/恍然大悟）
- 对比已有文章的差异点

### 2.5 用户选角度

展示 3 个角度，等用户选一个。选定后生成写作指令，进入 Step 3。

---

## Step 3 — 写初稿

按选定角度写 `output/<slug>/draft.md`。

### 3.1 目录命名

用 ASCII slug，不用中文。格式：`output/<英文描述>-YYYY-MM-DD/`

### 3.2 写作规则

- 正文至少 **1000 汉字**，推荐 **1100-1300**
- 结构参考：**先抛观点 → 再时间线/事件 → 再技术翻人话 → 再案例 → 再行业判断**
- 图片之间必须有文字间隔，禁止两张 `![](images/xxx.jpg)` 连续出现
- 每张图前后至少 1 段文字

### 3.3 稿型骨架

**A 模式（个人评论）：**
观点先行 → 个人经历/场景切入 → 功能/产品细节 → 社区反应 → 行业判断 → CTA

**B 模式（事件驱动）：**
事件概述（Who/What/When）→ 背景/前因 → 官方说了什么 → 社区/媒体反应 → 数据/影响 → 行业判断 → CTA

**C 模式（媒体分析）：**
现象描述 → 关键数据 → 多维度分析 → 竞品对比 → 趋势判断 → CTA

**D 模式（产品测评）：**
一句话定位 → 使用场景 → 功能详解（配图）→ 优缺点 → 对比竞品 → 适合谁 → CTA

### 3.4 自检清单

写完后自检：
- [ ] 字数 ≥ 1000 汉字
- [ ] H2 标题后有空行
- [ ] 图片不连续（每张图前后至少 1 段文字）
- [ ] 没有未填的占位符
- [ ] 有固定尾注

### 3.5 固定尾注（每篇必加）

```
（此处替换为你自己的关注引导语）
```

---

## Step 4 — AI 审核

### 4.1 运行 AI 特征扫描

```bash
cd scripts/wechat-auto
python3 scripts/ai_checker.py output/<slug>/draft.md
```

### 4.2 修复规则

如果扫描到 AI 特征（>0 处）：
1. 读取扫描结果（每条告诉你第几行、什么问题、怎么改）
2. 逐条修复，**铁律：改表达方式，不改事实和数据**
3. 修复后重新扫描，直到 0 处命中

| 扫描命中 | 修复方式 |
|---------|---------|
| 回头看、一目了然、体验很爽、省了不少事、真香 | 直接删掉 |
| 箭头流程图（→） | 改成口语描述 |
| 不是X而是Y（全文>1次） | 改成直接陈述 |
| 以前…现在…对比 | 只写现在，或写一个具体场景 |
| 本质上/核心上/说到底 | 换成更口语的说法 |
| 是什么概念? | 改成直接报数据 |
| 功能清单罗列 | 打散到具体经历里 |
| 同一场景出现两次 | 删掉重复的那次 |

### 4.3 字数校验

```bash
sed '/^#/d; /^!\[/d; /^$/d' output/<slug>/draft.md | python3 -c "
import sys, re
t = sys.stdin.read()
print(f'{len(re.findall(r\"[\u4e00-\u9fff]\", t))} 汉字')
"
```

不足 1000 字则补回内容。

---

## Step 5 — 审核

Step 4 完成后，**不要直接推草稿箱**。先把成品展示给用户审核。

### 展示内容

1. **全文 Markdown** — 输出 `draft.md` 的完整内容
2. **使用的图片** — 逐张读取展示
3. **字数统计**
4. **标题**

### 等待确认

- **「推」/「发」** → 进 Step 6
- **「改 XXX」** → 按反馈修改，改完重新展示
- **「不发了」** → 流程终止

**铁律：没收到明确的确认，绝不执行 Step 6。**

---

## Step 6 — 转 HTML + 推草稿箱

### 6.1 前置依赖

```bash
pip install md2wechat-legacy
```

### 6.2 执行推送

```bash
cd scripts/wechat-auto
python3 stage4_publish_wechat.py output/<slug>/draft.md --sync --author "你的名字"
```

可选参数：
- `--cover path/to/cover.jpg` — 指定封面图
- `--author "名字"` — 作者名（默认"作者"）

### 6.3 检查推送结果

- 看有无 `⚠ Image file not found` — 有则图片路径错误
- 看 `Content length` — 比无图版本明显增大才说明图片带进去了
- 看 `✓ Draft created successfully! Media ID:` — 确认推送成功

---

## 文件结构

```
scripts/wechat-auto/
  scripts/
    ai_checker.py              # AI 特征扫描工具
  tools/
    chart_gen.py               # 数据图表生成
    infographic_gen.py         # 信息图生成
  stage4_publish_wechat.py     # Markdown → HTML → 草稿箱
  output/
    <slug>/
      materials-combined.json   # 素材文件
      images/
        img-01.jpg
        img-02.png
        ...
      draft.md                  # 初稿 / 清洗后
      draft.wechat.html         # 最终 HTML（不手动改）
```

---

## Gotchas

1. **目录名不能有中文** — 脚本处理图片路径时会 URL encode 中文，导致找不到图片
2. **图片路径相对于 `wechat-auto/`** — 不是相对于 `output/<slug>/`
3. **H2 标题后必须有空行** — 否则标题和正文会合并到一行
4. **每次运行都会重新生成 HTML** — 不要手动改 `.wechat.html`，改 `draft.md` 再重跑
5. **图片 alt 不要填内容** — 微信会展示 alt 文字，留空即可（脚本自动处理）
6. **推送前确认图片全部下载成功** — 检查文件大小，0 字节说明下载失败
7. **默认至少 6 张图** — 封面/证据/官方/社媒/细节/总结六类图位
8. **正文截图统一宽 1080px**
9. **禁止整屏截图** — 不带桌面、Dock、菜单栏，只截证据区域
10. **正文 1000-1200 字** — Step 3 写完自检，Step 4 清洗后二次自检
11. **Step 5 审核是硬卡点** — 没收到用户确认，绝不执行 Step 6
12. **配图来源至少 3 个不同站点**
13. **图片之间必须有文字间隔** — 禁止连续两张图片
14. **禁用 icon/小图做正文配图** — <30KB 的图标不用于正文
15. **不要表格** — 用加粗列表替代

---

## 可自定义的部分

| 内容 | 位置 | 默认值 |
|------|------|--------|
| 作者名 | `stage4 --author` 参数 | "作者" |
| 固定尾注 | `draft.md` 最后一段 | 自定义关注引导语 |
| 素材源 | Step 1 搜索列表 | 可按领域调整 |
| 稿型骨架 | Step 3.3 | 可增删 |
| AI 审核规则 | `scripts/ai_checker.py` 的 `AI_RULES` | 可增删 |
| 图表配色 | `tools/chart_gen.py` 的 `PALETTES` | 可自定义 |

---

## License

MIT
