# -*- coding: utf-8 -*-
"""Generate the Lite Chinese charset files (tools/zh_lite_*.txt).

Small (11px) table: every Chinese character drawn at size 1 in dtl_ui.c plus
the names in dt_analyzer.c. Big (20px) table: every character drawn at size
2 or more. Characters only ever drawn big stay out of the small table, which
keeps both tables as small as the flash needs.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from tools.dtl_zh import _literals

# Literals drawn with size >= 2 (l_text / l_textf / l_lines): the menu labels
# and cal names are in tables, so list them here too. Spaces/newlines only
# separate entries; only the non-ASCII characters are used.
BIG_TEXT = """
天线检查
调谐模式
SWR 曲线
校准
设置
屏幕
旋钮
开机
ITU 区域
PC 连接
触摸校准
固件
关于
HF 全段
VHF/UHF
LoRa/33cm
ADS-B
开路
短路
负载
无负载
测量中...
好
可以
高
未保存
已校准
DUDE 认证
剪短
加长
已对准
无最低点
未校准
SWR 偏高
"""


def main():
    allc = set()
    small_only = set()
    big = set(ch for ch in BIG_TEXT if ord(ch) > 0x7F)
    for f in ["vna_modules/dtl_ui.c"]:
        src = io.open(os.path.join(HERE, f), encoding="utf-8").read()
        for ln, t in _literals(src):
            for c in t:
                if ord(c) > 0x7F:
                    allc.add(c)
                    if t not in BIG_TEXT.split("\n"):
                        small_only.add(c)
    src = io.open(os.path.join(HERE, "vna_modules/dt_analyzer.c"), encoding="utf-8").read()
    for ln, t in _literals(src):
        for c in t:
            if ord(c) > 0x7F:
                allc.add(c)
                small_only.add(c)
    # Most big labels are also drawn small (screen titles, cal names), so the
    # small table keeps every character the Lite UI can show.
    small = set(allc)
    io.open(os.path.join(HERE, "tools/zh_lite_small_chars.txt"), "w", encoding="utf-8", newline="\n").write("".join(sorted(small)))
    io.open(os.path.join(HERE, "tools/zh_lite_big_chars.txt"), "w", encoding="utf-8", newline="\n").write("".join(sorted(big)))
    print("small %d  big %d  (big-only %d)" % (len(small), len(big), len(big - small_only)))


if __name__ == "__main__":
    main()
