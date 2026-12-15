# -*- coding: utf-8 -*-
"""把 DipStick Lite 界面（vna_modules/dtl_ui.c）的字符串换成中文。

用法：
    python tools/dtl_zh.py apply   # 应用翻译（幂等：已经翻译过的不动）
    python tools/dtl_zh.py list    # 列出还没翻译的字符串
    python tools/dtl_zh.py chars   # 统计用到的汉字
"""

import io
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ["vna_modules/dtl_ui.c"]

TR = {
    # ---- 菜单 / 标题 ----
    "Antenna Check": "天线检查", "Tune Mode": "调谐模式", "SWR Chart": "SWR 曲线",
    "Smith Chart": "史密斯圆图", "HF Overview": "HF 总览", "Cable Check": "线缆检查",
    "Coax Test": "同轴测试", "Calibrate": "校准", "Settings": "设置",
    "Generator": "信号源", "Screen": "屏幕", "Jog": "旋钮", "Power on": "开机",
    "ITU region": "ITU 区域", "PC link": "PC 连接", "Touch cal": "触摸校准",
    "Firmware": "固件", "About": "关于",
    "ANTENNA CHECK": "天线检查", "TUNE MODE": "调谐模式", "SWR CHART": "SWR 曲线",
    "SMITH CHART": "史密斯圆图", "HF OVERVIEW": "HF 总览", "CABLE CHECK": "线缆检查",
    "COAX TEST": "同轴测试", "ABOUT": "关于", "SETTINGS": "设置",
    # ---- 校准范围 / 标准件 ----
    "HF ALL": "HF 全段", "VHF/UHF": "VHF/UHF", "LoRa/33cm": "LoRa/33cm", "ADS-B": "ADS-B",
    "OPEN": "开路", "SHORT": "短路", "LOAD": "负载",
    "an OPEN": "开路器", "a SHORT": "短路器", "a LOAD": "负载",
    "SHORTED": "短路", "OPEN END": "末端开路", "NO CAL": "未校准",
    "NOT CALIBRATED": "未校准", "Calibrated": "已校准", "Not saved": "未保存",
    "1.5-31 MHz": "1.5-31 MHz", "45-475 MHz": "45-475 MHz",
    # ---- 设置值 ----
    "turned": "已翻转", "ports up": "端口朝上", "reversed": "反向", "normal": "正常",
    "menu": "菜单", "last band": "上次频段", "serial port": "串口",
    "press again": "再按一次", "DFU mode": "DFU 模式",
    # ---- 软键 ----
    "MENU": "菜单", "UP": "上", "DOWN": "下", "BACK": "返回", "RESET": "复位",
    "BAND-": "频段-", "BAND+": "频段+", "BANDS": "频段", "CAL": "校准",
    "TUNE MODE ": "调谐模式", "STEP": "步进", "NEXT": "下一步", "MEASURE": "测量",
    "AGAIN": "重试", "CALIBRATE": "校准", "IGNORE": "忽略", "REDO": "重做",
    "START": "开始", "CHECK": "检查", "FT": "ft", "COAX": "线型", "COAX": "线型",
    # ---- 天线检查 ----
    "No load": "无负载", "Check the coax and connector.": "检查同轴线和接头。",
    "HIGH": "高", "GOOD": "好", "OK": "可以", "%.2f at %.3f": "%.2f @ %.3f",
    "BEST SWR": "最佳 SWR", "Z AT TARGET": "目标阻抗 Z",
    "TARGET (TAP TO TYPE)": "目标（点按输入）",
    "MODE (TAP OR PUSH)": "模式（点按或旋钮）",
    "SHORTEN": "剪短", "LENGTHEN": "加长", "ON TARGET": "已对准",
    "The dip is outside the sweep.": "最低点在扫描范围外。",
    "NO DIP": "无最低点",
    "Dummy load, lossy coax or broadband.": "假负载、有损同轴线或宽带天线。",
    "Outside this band's sweep": "超出本频段扫描范围",
    "Too low: 10 kHz or more": "太低：低于 10 kHz",
    "Too high for this unit": "超出本机频率上限",
    # ---- 调谐模式 ----
    "best %.2f": "最佳 %.2f",
    "FREQUENCY (TAP TO TYPE)": "频率（点按输入）",
    # ---- 曲线 ----
    "IMPEDANCE": "阻抗", "SWR HIGH": "SWR 偏高",
    "capacitive": "容性", "inductive": "感性",
    "No HF calibration": "没有 HF 校准", "Calibrate HF ALL first.": "请先校准 HF 全段。",
    # ---- 线缆检查 ----
    "Far end open,\nthen MEASURE": "远端开路，\n然后测量",
    "Too long": "太长", "No reading": "无读数",
    "Too long to measure.": "太长，无法测量。",
    "Calibrate the HF range first.": "请先校准 HF 频段。",
    "Far end loaded": "远端带载",
    "Take the antenna or load off.\nA very long or lossy cable\nreads this way too.":
        "请取下天线或负载。\n很长或有损的线缆\n也会这样显示。",
    "Should it be open? Then there's\na short at this distance.":
        "本来应该开路？\n那这个距离上有短路。",
    "Length uses the coax's VF.": "长度按线型速度系数计算。",
    # ---- 同轴测试 ----
    "Real length of the cable (optional)": "线缆实际长度（可选）",
    "Not given": "未填写",
    "STEP (TAP TO CHANGE)": "步进（点按更改）",
    "Enter the length you measured and\nCoax Test works out its velocity\nfactor (VF). Leave it at 0 to skip:\nthe impedance (Z0) needs no length.":
        "输入实测长度，同轴测试会\n算出速度系数 (VF)。留 0 可跳过：\n阻抗 (Z0) 不需要长度。",
    "Step %d of 2": "第 %d 步 / 2",
    "COAX (jog)": "线型（旋钮）",
    "Cable on PORT 1 (CH0), far end": "线缆接 PORT 1 (CH0)，远端",
    "Now put a SHORT on the far end": "现在把短路器接到远端",
    "Nothing on the far end.": "远端什么都不接。",
    "A shorting plug, or the centre": "短路插头，或把芯线",
    "pin tied to the shield.": "接到屏蔽层。",
    "No reading: calibrate HF ALL": "无读数：先校准 HF 全段",
    "Far end loaded: take the": "远端带载：请取下",
    "The far end reads as a short.": "远端读起来是短路。",
    "The far end doesn't read as": "远端读起来不是",
    "(and VHF/UHF for short cables).": "（短线还需 VHF/UHF）。",
    "antenna or load off.": "天线或负载。",
    "Open it (or a fault?) and MEASURE.": "把它断开（或故障？）再测量。",
    "a short. Check it and MEASURE.": "短路。检查后重新测量。",
    "IMPEDANCE (Z0)": "阻抗 (Z0)",
    "Couldn't tell": "无法判断",
    "Try a longer cable, or check both ends.": "试根长线，或检查两端。",
    "VELOCITY FACTOR": "速度系数",
    "LENGTH (YOURS)": "长度（实测）",
    "That VF is unlikely: check the length.": "该 VF 不太可能：请检查长度。",
    "enter a length": "输入长度",
    "DELAY (ONE WAY)": "延时（单程）",
    "Z0 from open and short: needs no VF.": "Z0 由开路和短路算出，不需 VF。",
    "Most coax is 50 or 75 ohm.": "多数同轴线为 50 或 75 欧。",
    # ---- 校准 ----
    "Step %d of 3": "第 %d 步 / 3",
    "Attach the": "接上",
    "On PORT 1 (CH0), finger-tight,\nthen MEASURE.": "接到 PORT 1 (CH0)，手指拧紧，\n然后按测量。",
    "done": "完成", "now": "现在",
    "OPEN and LOAD read alike:\nredo OPEN.": "开路与负载读数相同：\n重做开路。",
    "The OPEN step read a LOAD:\nredo OPEN.": "开路一步读到了负载：\n重做开路。",
    "That reads like %s.": "这读起来像 %s。",
    "Check the part.": "检查标准件。",
    "Flash didn't keep the calibration.\nTry again; if it fails again,\nplease open an issue on GitHub.":
        "闪存未能保存校准。\n请重试；若仍失败，\n请在 GitHub 提 issue。",
    "Every band in this range now\nuses it.": "该范围内的频段\n现在都使用它。",
    # ---- 关于 ----
    "Community built": "社区制作", "by Dude Tested and Friends": "by Dude Tested and Friends",
    "Free and open source (GPL).\nBuilt on NanoVNA-D by DiSlord,\nfrom the original NanoVNA by edy555.":
        "自由开源 (GPL)。\n基于 DiSlord 的 NanoVNA-D，\n源自 edy555 的 NanoVNA。",
    "DUDE APPROVED": "DUDE 认证",
    # ---- 键盘 / 提示 ----
    "ENTER TARGET": "输入目标", "ENTER FREQUENCY": "输入频率",
    "Type it, then press kHz or MHz.": "输入后按 kHz 或 MHz。",
    # ---- 其它 ----
    "Measuring...": "测量中...", "MORE ABOVE": "上面更多", "MORE BELOW": "下面更多",
    "DT": "DT", "DipStick": "DipStick", "Lite": "Lite", "DIPSTICK LITE": "DIPSTICK LITE",
    "Si5351": "Si5351", "MS5351": "MS5351", "SWC5351": "SWC5351", "USB": "USB",
    "RG-58": "RG-58", "RG-8X": "RG-8X", "RG-213": "RG-213", "LMR-240": "LMR-240",
    "LMR-400": "LMR-400", "RG-174": "RG-174", "RG-316": "RG-316", "RG-6": "RG-6",
    "RG-59": "RG-59", "31 MHz": "31 MHz",
    "github.com/HamRadioDude/\nNanoVNA-DipStick": "github.com/HamRadioDude/\nNanoVNA-DipStick",
    "ft": "ft", "m": "m", "ohm": "ohm", "欧": "ohm", "kHz": "kHz", "MHz": "MHz",
}


def _literals(src):
    out = []
    i, n = 0, len(src)
    line = 1
    while i < n:
        c = src[i]
        if c == "\n":
            line += 1
            i += 1
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if c == "'":
            j = i + 1
            while j < n and src[j] != "'":
                if src[j] == "\\":
                    j += 1
                j += 1
            i = j + 1
            continue
        if c == '"':
            j = i + 1
            buf = []
            while j < n:
                d = src[j]
                if d == "\\" and j + 1 < n:
                    buf.append(src[j:j + 2]); j += 2; continue
                if d == '"':
                    break
                buf.append(d); j += 1
            out.append((line, "".join(buf)))
            i = j + 1
            continue
        i += 1
    return out


def apply():
    tab = {k.replace("\n", "\\n"): v for k, v in TR.items()}
    changed = 0
    for f in FILES:
        p = os.path.join(HERE, f)
        src = io.open(p, encoding="utf-8").read()
        out = []
        i, n = 0, len(src)
        while i < n:
            ch = src[i]
            if ch == "/" and i + 1 < n and src[i + 1] == "/":
                j = src.find("\n", i)
                j = n if j < 0 else j
                out.append(src[i:j]); i = j; continue
            if ch == "/" and i + 1 < n and src[i + 1] == "*":
                j = src.find("*/", i + 2)
                j = n if j < 0 else j + 2
                out.append(src[i:j]); i = j; continue
            if ch == "'":
                j = i + 1
                while j < n and src[j] != "'":
                    if src[j] == "\\":
                        j += 1
                    j += 1
                out.append(src[i:j + 1]); i = j + 1; continue
            if ch == '"':
                j = i + 1
                buf = []
                while j < n:
                    c = src[j]
                    if c == "\\" and j + 1 < n:
                        buf.append(src[j:j + 2]); j += 2; continue
                    if c == '"':
                        break
                    buf.append(c); j += 1
                lit = "".join(buf)
                if lit in tab and tab[lit] != lit:
                    v = tab[lit].replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t")
                    out.append('"' + v + '"')
                    changed += 1
                else:
                    out.append(src[i:j + 1])
                i = j + 1
                continue
            out.append(ch)
            i += 1
        new = "".join(out)
        if new != src:
            io.open(p, "w", encoding="utf-8", newline="\n").write(new)
    print("替换了 %d 处" % changed)


def report():
    seen = set()
    for f in FILES:
        src = io.open(os.path.join(HERE, f), encoding="utf-8").read()
        for ln, t in _literals(src):
            if len(t) < 2 or t in seen or t in TR:
                continue
            if all(ord(c) < 128 for c in t) and any(c.isalpha() for c in t):
                seen.add(t)
                print("%s:%d | %s" % (f.split("/")[-1], ln, t))


def chars():
    s = set()
    for v in TR.values():
        for c in v:
            if ord(c) > 0x7F:
                s.add(c)
    print(len(s))
    print("".join(sorted(s)))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "apply":
        apply()
    elif cmd == "chars":
        chars()
    else:
        report()
