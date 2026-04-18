#!/usr/bin/env python3
"""
AI 特征扫描工具

扫描 Markdown 文章中的 AI 生成痕迹，输出命中行号 + 修复建议。
可自定义规则列表（AI_RULES）适配不同写作风格。

用法：
  python3 ai_checker.py <draft.md>
"""

import re
import sys
from pathlib import Path

# ---- 扫描规则 ----
# 每条规则包含：name（规则名）、pattern（正则）、fix（修复建议）
# skip: True 的规则会保留（不报错）
# 你可以根据自己的写作风格增删规则

AI_RULES = [
    {
        "name": "回头看",
        "pattern": r"回头看",
        "fix": "删掉",
    },
    {
        "name": "不是X而是Y",
        "pattern": r"不是.{2,20}而是",
        "fix": "全篇最多保留一次，多的删掉或改成直接陈述",
    },
    {
        "name": "一目了然",
        "pattern": r"一目了然",
        "fix": "删掉",
    },
    {
        "name": "体验很爽",
        "pattern": r"体验.{0,3}(很爽|真的很爽)",
        "fix": "删掉",
    },
    {
        "name": "省了不少事",
        "pattern": r"省了.{0,5}(不少|很多)事",
        "fix": "改成具体省了什么",
    },
    {
        "name": "不是一帆风顺",
        "pattern": r"不是一帆风顺",
        "fix": "删掉",
    },
    {
        "name": "本质上/核心上/说到底",
        "pattern": r"(本质上|核心上|说到底)",
        "fix": "删掉或换成口语",
    },
    {
        "name": "箭头流程图",
        "pattern": r"→",
        "fix": "改成口语描述",
    },
    {
        "name": "是什么概念",
        "pattern": r"是什么概念",
        "fix": "改成直接陈述",
    },
    {
        "name": "这些数字背后",
        "pattern": r"这些数字背后",
        "fix": "删掉过渡句",
    },
    {
        "name": "真香",
        "pattern": r"真香",
        "fix": "删掉",
    },
    {
        "name": "以前...现在...对比",
        "pattern": r"以前.{5,30}(现在|但现在|现在不一样)",
        "fix": "不要 before/after 对比，直接写现在的场景",
    },
    {
        "name": "不是因为...是因为",
        "pattern": r"不是因为.{3,15}是因为",
        "fix": "改成直接陈述",
    },
    {
        "name": "干半天还漏一堆",
        "pattern": r"干半天.{0,5}还漏",
        "fix": "真实表达，保留",
        "skip": True,
    },
]


def scan_article(text: str) -> list[dict]:
    """扫描文章，返回命中列表"""
    hits = []
    for rule in AI_RULES:
        if rule.get("skip"):
            continue
        for m in re.finditer(rule["pattern"], text):
            line_no = text[:m.start()].count("\n") + 1
            hits.append({
                "rule": rule["name"],
                "line": line_no,
                "match": m.group(),
                "fix": rule["fix"],
            })
    return hits


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 ai_checker.py <draft.md>")
        sys.exit(1)

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"❌ 文件不存在: {path}")
        sys.exit(1)

    text = path.read_text(encoding="utf-8")
    hits = scan_article(text)

    print(f"扫描文件: {path}")
    print(f"发现 {len(hits)} 个疑似 AI 特征:\n")

    for i, h in enumerate(hits, 1):
        print(f"  {i}. 第{h['line']}行 [{h['rule']}] \"{h['match']}\"")
        print(f"     建议: {h['fix']}")
        print()

    if not hits:
        print("✅ 未发现 AI 特征，文章可用。")
    else:
        print(f"⚠️  需要修复 {len(hits)} 处。")


if __name__ == "__main__":
    main()
