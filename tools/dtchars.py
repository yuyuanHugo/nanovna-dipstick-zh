# -*- coding: utf-8 -*-
"""从模拟器的 “DTF <表> <码点>” 记录里收集每档字号真正画到的字。

dt_gfx.c 在 -DDT_DEBUG_FONTS 下每画一个中文字就向 stderr 打一行
“DTF <0..3> <U+XXXX>”，其中 0 = 11px 小字、1 = 13px 正文、2 = 20px 大字、
3 = 28px 标题。这个脚本把它变成 tools/zh_*_chars.txt，供 dtfont_zh.py 用。

用法（先按 tools/sim 的方式编译 dt_sim 并加上 -DDT_DEBUG_FONTS）：
    ./dt_sim > /dev/null 2> /tmp/fontchars.log
    python tools/dtchars.py /tmp/fontchars.log

脚本还会扫一遍界面源码里没被记录到的非 ASCII 字符，提醒有没有漏掉
（只出现在没走到的分支里的字，比如别的机型的文案）。

已收录但模拟器没画到的字请手工加进对应的 zh_*_chars.txt：
    zh_small_chars.txt  11px 小字（状态栏、列表右侧的值、小注释）
    zh_body_chars.txt   13px 正文（说明段落、列表标签）
    zh_big_chars.txt    20px 大字（列表标题、大数字旁的标签）
    zh_title_chars.txt  28px 标题（页面顶部大字）
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = ["zh_small_chars.txt", "zh_body_chars.txt", "zh_big_chars.txt", "zh_title_chars.txt"]
SRC = ["vna_modules/dt_screens.c", "vna_modules/dt_ui.c", "vna_modules/dt_analyzer.c"]


def lits_of(path):
    src = io.open(path, encoding="utf-8").read()
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    out = []
    for ln in src.split("\n"):
        out += re.findall(r'"((?:[^"\\]|\\.)*)"', ln.split("//")[0])
    return out


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    sets = [set(), set(), set(), set()]
    seen = 0
    for ln in io.open(sys.argv[1], encoding="utf-8", errors="replace"):
        if not ln.startswith("DTF"):
            continue
        _, n, cp = ln.split()
        seen += 1
        c = chr(int(cp, 16))
        if ord(c) > 0x7F:
            sets[int(n)].add(c)
    for name, s in zip(NAMES, sets):
        path = os.path.join(HERE, "tools", name)
        old = set()
        if os.path.exists(path):
            old = set(ch for ch in io.open(path, encoding="utf-8").read() if ord(ch) > 0x7F)
        merged = old | s
        io.open(path, "w", encoding="utf-8", newline="\n").write("".join(sorted(merged, key=ord)) + "\n")
        print("%-20s %3d 个（本次新增 %d）" % (name, len(merged), len(merged - old)))

    covered = set().union(*sets)
    missed = {}
    for f in SRC:
        for s in lits_of(os.path.join(HERE, f)):
            for c in s:
                if ord(c) > 0x7F and c not in covered:
                    missed.setdefault(c, set()).add(f)
    if missed:
        print("\n源码里有、模拟器这次没画到的字（检查是否要手工补进对应字表）：")
        print("  " + " ".join(sorted(missed, key=ord)))
        for c in sorted(missed, key=ord):
            print("  U+%04X %s  %s" % (ord(c), c, " ".join(sorted(os.path.basename(x) for x in missed[c]))))
    else:
        print("\n源码里所有非 ASCII 字符都已覆盖。")
    print("\n共读到 %d 行绘制记录。" % seen)
    return 0


if __name__ == "__main__":
    sys.exit(main())
