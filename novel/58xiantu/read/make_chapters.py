#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
五八仙途 · 章节 HTML 生成器

按章节号范围，从全集 markdown 里拆出正文，生成站点用的 ch-N.html。
生成结构与站点现有章节（ch-1.html ~ ch-20.html）完全一致：
    <body bookid="58xiantu" chapter="N" hasnext="true">

用法
----
1) 交互式（推荐，双击或在当前目录运行，按提示输入起止章节号）：
       python make_chapters.py

2) 直接给范围：
       python make_chapters.py 21 69

3) 指定文件位置 / 覆盖策略：
       python make_chapters.py 21 69 --md "D:\\...\\五八仙途_全集_正文.md" --out "E:\\Server\\novel\\58xiantu\\read" --force

参数
----
    --md      全集 markdown 路径（不给则用上次记住的，或自动找同目录下的 *.md）
    --out     章节 html 输出目录（默认：脚本所在目录）
    --force   已存在的章节内容不同时直接覆盖（默认交互询问 / 无人值守时跳过）
    --skip    已存在的章节一律不覆盖
    --dry-run 只打印将要做什么，不写文件

首次用过一次后，md 路径与输出目录会记在脚本同目录的 .chapter_gen.json，
下次直接回车即可。
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys

NUM = {"零": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4, "五": 5,
       "六": 6, "七": 7, "八": 8, "九": 9}

HEAD_RE = re.compile(r"^###\s*第([零一二三四五六七八九十百两]+)章\s*(.*)$")
VOL_RE = re.compile(r"^##\s+")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
CONFIG_NAME = ".chapter_gen.json"

TPLE = """<!DOCTYPE html>
<html lang="zh-CN" onselectstart="return false">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><rect x='4' y='3' width='16' height='18' rx='2' fill='%23223055'/><rect x='8' y='7' width='8' height='1.5' fill='%23d9b86a'/><rect x='8' y='10.5' width='6' height='1.5' fill='%23d9b86a'/></svg>">
<link rel="stylesheet" href="/novel/chapter.css">
<script>(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i+"?ref=bwt";y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y)})(window,document,"clarity","script","v60r6kypoj");</script>
</head>
<body bookid="58xiantu" chapter="__NUM__" hasnext="true">
<div readpg>
  <article class="ui">
    <div class="sfdec">五八仙途 · 第 __NUM__ 章</div>
    <h1>__NAME__</h1>
__BODY__
    <div chnav>
      <button id="prevBtn">上一章</button>
      <a class="atcl" href="../index.html">返回目录</a>
      <button id="nextBtn">下一章</button>
    </div>
  </article>
</div>

<script src="/novel/chapter.js"></script>
</body>
</html>
"""


# ---------------------------------------------------------------- 基础工具
def cn2int(s: str) -> int:
    """中文数字转整数：一 / 十 / 二十一 / 一百零一 / 五百零一"""
    sec, n = 0, 0
    for ch in s:
        if ch in NUM:
            n = NUM[ch]
        elif ch == "十":
            sec += (n or 1) * 10
            n = 0
        elif ch == "百":
            sec += (n or 1) * 100
            n = 0
    return sec + n


def script_dir() -> str:
    return os.path.dirname(os.path.abspath(__file__))


def load_config() -> dict:
    p = os.path.join(script_dir(), CONFIG_NAME)
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_config(cfg: dict) -> None:
    p = os.path.join(script_dir(), CONFIG_NAME)
    try:
        with open(p, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass  # 记不住也不影响生成


def ask(prompt: str, default: str = "") -> str:
    tip = "%s [%s]: " % (prompt, default) if default else "%s: " % prompt
    try:
        val = input(tip).strip()
    except EOFError:
        val = ""
    return val or default


def ask_int(prompt: str, default: int | None = None) -> int:
    while True:
        raw = ask(prompt, "" if default is None else str(default))
        m = re.fullmatch(r"\s*(\d+)\s*", raw)
        if m:
            return int(m.group(1))
        if raw and re.fullmatch(r"[零一二三四五六七八九十百两]+", raw):
            return cn2int(raw)
        print("  请输入阿拉伯数字章节号，例如 21。")


# ---------------------------------------------------------------- md 解析
def parse_md(path: str) -> dict:
    """返回 {章节号: {"title": 完整标题, "name": 标题主体, "paras": [...]}}"""
    with open(path, encoding="utf-8-sig") as f:
        lines = f.read().splitlines()

    chapters: dict[int, dict] = {}
    cur = None
    for raw in lines:
        s = raw.strip()
        m = HEAD_RE.match(s)
        if m:
            cur = {"num": cn2int(m.group(1)),
                   "title": s.lstrip("#").strip(),
                   "name": m.group(2).strip(),
                   "paras": []}
            chapters.setdefault(cur["num"], cur)
            continue
        if VOL_RE.match(s) or s.startswith("# "):
            cur = None
            continue
        if cur is None or not s:
            continue
        cur["paras"].append(BOLD_RE.sub(r"\1", s))
    return chapters


def render(ch: dict) -> str:
    body = "\n".join("<p>%s</p>" % html.escape(p, quote=False) for p in ch["paras"])
    return (TPLE.replace("__TITLE__", html.escape(ch["title"], quote=False))
               .replace("__NAME__", html.escape(ch["name"], quote=False))
               .replace("__NUM__", str(ch["num"]))
               .replace("__BODY__", body))


# ---------------------------------------------------------------- 主流程
def main() -> int:
    ap = argparse.ArgumentParser(
        description="按章节号范围，从全集 markdown 生成 ch-N.html",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("start", nargs="?", type=int, help="起始章节号")
    ap.add_argument("end", nargs="?", type=int, help="结尾章节号（含）")
    ap.add_argument("--md", help="全集 markdown 路径")
    ap.add_argument("--out", help="章节 html 输出目录")
    ap.add_argument("--force", action="store_true", help="内容不同时直接覆盖")
    ap.add_argument("--skip", action="store_true", help="已存在的一律不覆盖")
    ap.add_argument("--dry-run", action="store_true", help="只预览不写文件")
    args = ap.parse_args()

    cfg = load_config()
    # 配置里的路径可能已经失效（换机器、挪文件夹），失效就当没记过
    if cfg.get("md") and not os.path.isfile(cfg["md"]):
        cfg.pop("md")
    if cfg.get("out") and not os.path.isdir(cfg["out"]):
        cfg.pop("out")
    interactive = args.start is None or args.end is None

    # 1) md 路径
    md = args.md or cfg.get("md")
    if not md or not os.path.isfile(md):
        guess = [f for f in sorted(os.listdir(script_dir()))
                 if f.lower().endswith(".md")]
        if interactive:
            print("=" * 56)
            print(" 五八仙途 · 章节 HTML 生成器")
            print("=" * 56)
            md = ask("markdown 文件路径", guess[0] if guess else "")
        elif guess:
            md = guess[0]
        if not md:
            print("没有指定 markdown 文件。")
            return 2
        if not os.path.isabs(md):
            md = os.path.join(script_dir(), md)
    if not os.path.isfile(md):
        print("找不到 markdown 文件：%s" % md)
        return 2

    # 2) 输出目录
    out = args.out or cfg.get("out") or script_dir()
    if interactive:
        out = ask("章节 html 输出目录", out)
    out = os.path.abspath(out)
    if not os.path.isdir(out):
        os.makedirs(out, exist_ok=True)

    # 3) 章节范围
    chapters = parse_md(md)
    if not chapters:
        print("markdown 里没解析到章节标题（应形如 “### 第一章 学渣的日常”）。")
        return 3
    lo, hi = min(chapters), max(chapters)

    if interactive:
        print("  全书已解析：%d 章（%d - %d），缺章号 %d 个"
              % (len(chapters), lo, hi, hi - lo + 1 - len(chapters)))
        start = args.start if args.start is not None else ask_int("起始章节号", lo)
        end = args.end if args.end is not None else ask_int("结尾章节号（含）", min(lo + 9, hi))
    else:
        start, end = args.start, args.end

    if start > end:
        start, end = end, start

    todo = [n for n in range(start, end + 1) if n in chapters]
    missing = [n for n in range(start, end + 1) if n not in chapters]
    if not todo:
        print("范围内没有可用章节。")
        return 4

    print("-" * 56)
    print("markdown ：%s" % md)
    print("输出目录 ：%s" % out)
    print("生成范围 ：%d - %d（共 %d 章）" % (start, end, len(todo)))
    if missing:
        print("md 里缺这些章号，已跳过：%s" % missing)
    if args.dry_run:
        print("** 预览模式，不写文件 **")
    print("-" * 56)

    created = overwritten = skipped = 0
    ask_cover = not (args.force or args.skip or args.dry_run)

    for n in todo:
        ch = chapters[n]
        path = os.path.join(out, "ch-%d.html" % n)
        data = render(ch)

        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                old = f.read()
            if old == data:
                print("ch-%-3d 已是最新，跳过" % n)
                skipped += 1
                continue
            if args.dry_run:
                print("ch-%-3d 存在且内容不同 → 将覆盖" % n)
                overwritten += 1
                continue
            if args.skip:
                print("ch-%-3d 存在且内容不同 → 按 --skip 不覆盖" % n)
                skipped += 1
                continue
            do = True
            if ask_cover:
                ans = ask("ch-%d 已存在且与 md 不同，覆盖？(y=覆盖 / a=全部覆盖 / 其它=跳过)" % n, "y")
                if ans.lower() == "a":
                    ask_cover = False
                    args.force = True
                elif ans.lower() not in ("y", "yes", ""):
                    print("ch-%-3d 跳过" % n)
                    skipped += 1
                    continue
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(data)
            print("ch-%-3d 覆盖  %s（%d 段）" % (n, ch["title"], len(ch["paras"])))
            overwritten += 1
        else:
            if args.dry_run:
                print("ch-%-3d 将新建  %s（%d 段）" % (n, ch["title"], len(ch["paras"])))
                created += 1
                continue
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(data)
            print("ch-%-3d 新建  %s（%d 段）" % (n, ch["title"], len(ch["paras"])))
            created += 1

    print("-" * 56)
    print("完成：新建 %d，覆盖 %d，跳过 %d%s"
          % (created, overwritten, skipped, "（预览）" if args.dry_run else ""))

    if not args.dry_run:
        save_config({"md": md, "out": out})
        print("下次运行会沿用这两个路径。")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n已取消。")
        sys.exit(130)
#（注：内容由AI生成）
