#!/usr/bin/env python3
"""Stage 4: Markdown → 微信公众号 HTML → 可选推草稿箱。

用法：
  python3 stage4_publish_wechat.py <draft.md>                 # 仅转换 HTML
  python3 stage4_publish_wechat.py <draft.md> --sync          # 转 HTML + 推草稿箱
  python3 stage4_publish_wechat.py <draft.md> --sync --author "名字" --cover cover.jpg

依赖：
  pip install md2wechat-legacy
"""

from __future__ import annotations

import argparse
import re
import subprocess
import tempfile
from pathlib import Path


def sh(cmd: list[str], *, timeout: int = 600, cwd=None) -> str:
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout).strip() or f'command failed: {cmd}')
    return r.stdout.strip()


def extract_title(md: str) -> str:
    for line in md.splitlines():
        if line.startswith('# '):
            return line[2:].strip()
    return '未命名文章'


def extract_digest(md: str) -> str:
    lines = []
    for line in md.splitlines():
        s = line.strip()
        if not s or s.startswith('#') or s.startswith('['):
            continue
        lines.append(s)
    return ' '.join(lines)[:120]


def _is_hr(line: str) -> bool:
    s = line.strip()
    return bool(re.fullmatch(r'(?:[-*_]\s*){3,}', s))


def _is_image(line: str) -> bool:
    return bool(re.match(r'^!\[[^\]]*\]\([^\)]+\)\s*$', line.strip()))


def strip_title(md: str) -> str:
    lines = md.splitlines()
    if lines and lines[0].startswith('# '):
        lines = lines[1:]
        while lines and not lines[0].strip():
            lines = lines[1:]
    return '\n'.join(lines).strip() + '\n'


def strip_image_captions(md: str) -> str:
    return re.sub(r'!\[[^\]]*\]\(([^\)]+)\)', r'![](\1)', md)


def strip_image_dividers(md: str) -> str:
    lines = md.splitlines()
    kept: list[str] = []
    total = len(lines)
    for i, line in enumerate(lines):
        if not _is_hr(line):
            kept.append(line)
            continue

        prev_nonempty = ''
        for j in range(i - 1, -1, -1):
            if lines[j].strip():
                prev_nonempty = lines[j]
                break

        next_nonempty = ''
        for j in range(i + 1, total):
            if lines[j].strip():
                next_nonempty = lines[j]
                break

        if _is_image(prev_nonempty) or _is_image(next_nonempty):
            continue
        kept.append(line)
    return '\n'.join(kept)


def strip_heading_numbers(md: str) -> str:
    cleaned = []
    for line in md.splitlines():
        m = re.match(r'^(#{2,6})\s+(.+)$', line)
        if not m:
            cleaned.append(line)
            continue
        hashes, title = m.groups()
        title = re.sub(r'^\s*\d+\s*(?:[./、:：\-]|\))\s*', '', title)
        cleaned.append(f'{hashes} {title}')
    return '\n'.join(cleaned)


def sanitize_html_for_wechat(html: str) -> str:
    """微信编辑器兼容处理"""
    html = re.sub(
        r'<span class="prefix"[^>]*>.*?</span>',
        '<span class="prefix" style="display: none;"></span>',
        html,
        flags=re.S,
    )
    # 收紧 H2 间距
    html = re.sub(r'margin: 4em auto 2em', 'margin: 1.5em auto 1em', html)
    # 收紧图片间距
    html = re.sub(r'margin-top: 10px; margin-bottom: 10px', 'margin-top: 5px; margin-bottom: 5px', html)
    # 防止图片拉伸
    html = re.sub(r'(<img[^>]*?)>', r'\1 style="height: auto;">', html)
    return html


def sanitize_for_wechat(md: str) -> str:
    md = strip_title(md)
    md = strip_heading_numbers(md)
    md = strip_image_captions(md)
    md = strip_image_dividers(md)
    return md


def main() -> None:
    parser = argparse.ArgumentParser(description='Markdown → 微信公众号 HTML / 草稿箱')
    parser.add_argument('markdown_file', help='Markdown 文件路径')
    parser.add_argument('--sync', action='store_true', help='同步到公众号草稿箱')
    parser.add_argument('--author', default='作者', help='作者名（默认"作者"）')
    parser.add_argument('--cover', help='封面图路径（可选）')
    args = parser.parse_args()

    md_path = Path(args.markdown_file).resolve()
    md = md_path.read_text(encoding='utf-8')
    title = extract_title(md)
    digest = extract_digest(md)
    html_path = md_path.with_suffix('.wechat.html')
    sanitized_md = sanitize_for_wechat(md)

    with tempfile.NamedTemporaryFile('w', suffix='.md', encoding='utf-8', delete=False, dir=md_path.parent) as tmp:
        tmp.write(sanitized_md)
        tmp_path = Path(tmp.name)

    try:
        sh(['md2wechat-legacy', 'convert', str(tmp_path), str(html_path)], timeout=600)
        html = html_path.read_text(encoding='utf-8')
        html = sanitize_html_for_wechat(html)
        html_path.write_text(html, encoding='utf-8')
        print(f'✅ 已生成 HTML: {html_path}')

        if args.sync:
            cmd = ['md2wechat-legacy', 'sync-html', str(html_path), '-t', title, '-a', args.author, '-d', digest]
            if args.cover:
                cmd.extend(['--cover', args.cover])
            out = sh(cmd, timeout=600, cwd=str(md_path.parent))
            print(out)
        else:
            print('ℹ️ 当前为 convert-only。若要推草稿箱，追加 --sync')
    finally:
        tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
