#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验生成结果：逐段比对 md 与 html，并检查 bookid/chapter/hasnext 与卷标。"""
import html
import os
import re
import sys

NUM = {"零": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4, "五": 5,
       "六": 6, "七": 7, "八": 8, "九": 9}
HEAD = re.compile(r"^###\s*第([零一二三四五六七八九十百两]+)章\s*(.*)$")


def cn2int(s):
    sec = n = 0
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


def main(md_path, outdir, upto):
    chs, cur = {}, None
    for line in open(md_path, encoding="utf-8").read().splitlines():
        s = line.strip()
        m = HEAD.match(s)
        if m:
            cur = cn2int(m.group(1))
            chs[cur] = []
            continue
        if s.startswith("## ") or s.startswith("# "):
            cur = None
            continue
        if cur is None or not s:
            continue
        chs[cur].append(re.sub(r"\*\*(.+?)\*\*", r"\1", s))

    bad = 0
    for n in range(1, upto + 1):
        p = os.path.join(outdir, "ch-%d.html" % n)
        if not os.path.exists(p):
            print("ch-%d 缺失" % n)
            bad += 1
            continue
        t = open(p, encoding="utf-8").read()
        ps = [html.unescape(x) for x in re.findall(r"<p>(.*?)</p>", t, re.S)]
        ok_body = ps == chs[n]
        ok_attr = ('<body bookid="58xiantu" chapter="%d" hasnext="true">' % n) in t
        ok_dec = ("五八仙途 · 第 %d 章" % n) in t
        if not (ok_body and ok_attr and ok_dec):
            bad += 1
        print("ch-%-2d md段=%d html段=%d 正文一致=%-5s 属性=%-5s 卷标=%-5s"
              % (n, len(chs[n]), len(ps), ok_body, ok_attr, ok_dec))
    print("不一致章节数:", bad)
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 20))
