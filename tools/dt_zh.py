# -*- coding: utf-8 -*-
"""把 DipStick 界面字符串换成中文。

用法：
    python tools/dt_zh.py apply   # 应用翻译（幂等：已经翻译过的不动）
    python tools/dt_zh.py list    # 列出还没翻译的字符串
    python tools/dt_zh.py chars   # 统计用到的汉字
"""

import io
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ["vna_modules/dt_screens.c", "vna_modules/dt_ui.c", "vna_modules/dt_analyzer.c"]

# 英文 -> 中文。只替换「整条字符串字面量完全相等」的情况。
TR = {
    # ---- 通用按钮 / 标题 ----
    "BACK": "返回", "MENU": "菜单", "UP": "上", "DOWN": "下", "OK": "确定",
    "CANCEL": "取消", "SELECT": "选择", "MEASURE": "测量", "IGNORE": "忽略",
    "AGAIN": "重试", "REDO": "重做", "START": "开始", "CHANGE": "更改",
    "DELETE": "删除", "COMPARE": "对比", "SAVE": "保存", "CAL": "校准",
    "CLEAR": "清除", "BAND": "频段", "MODE": "模式", "FREQ": "频率",
    "STEP": "步进", "TABLE": "表格", "CUSTOM": "自定义", "COAX": "同轴线",
    "CHART": "曲线", "HELP": "帮助", "NEXT": "下一步", "RESET": "复位",
    "TUNE": "调谐", "GROUP": "分组", "SCAN": "扫描", "BANDS": "频段",
    "MEASURING": "测量中", "REDO OPEN": "重做开路", "REDO SHORT": "重做短路",
    "REDO LOAD": "重做负载", "MEASURE AGAIN": "重新测量", "USE VF": "采用 VF",
    "OPEN": "开路", "SHORT": "短路", "LOAD": "负载",
    "STARTER": "初始", "CAL OK": "已校准", "NO CAL": "未校准", "HI": "高",
    "GOOD": "好", "HIGH": "高", "FLAT": "平坦",
    "DT": "DT", "NIGHT": "夜间", "DAY": "白天", "PHOSPHOR": "磷光", "CB SAFE": "高对比",
    "none": "无", "None": "无", "short": "短路", "open": "开路", "not used": "未使用",
    "resonant": "谐振", "now": "现在", "done": "完成", "measuring...": "测量中...",
    "check part": "核对标准件", "scanning...": "扫描中...", "press again": "再按一次",
    "replaces slots": "覆盖槽位", "calibrations": "校准数据", "imported": "已导入",
    "Not saved": "未保存", "Calibrated": "已校准", "Not given": "未填写",
    "Too long": "太长", "No load": "无负载", "SELECT": "选择",
    "flushed": "已刷新", "DIGITAL": "数据", "SSB": "SSB", "AM": "AM", "FM": "FM",
    "CW": "等幅报", "MURS": "MURS", "Marine": "海事", "GMRS/FRS": "GMRS/FRS",
    "CB": "CB", "Airband": "航空", "Not saved": "未保存",
    "STARTER": "初始",

    # ---- 主菜单 / 屏幕标题 ----
    "Antenna Check": "天线检查", "Multi-band Scan": "多频段扫描", "Tune Mode": "调谐模式",
    "SWR Chart": "SWR 曲线", "Cable Check": "线缆检查", "Saved Results": "保存的结果",
    "Calibrate": "校准", "Advanced": "高级", "Settings": "设置",
    "MAIN MENU": "主菜单", "ANTENNA CHECK": "天线检查", "MULTI-BAND SCAN": "多频段扫描",
    "SWR CHART": "SWR 曲线", "SMITH CHART": "史密斯圆图", "R + jX CHART": "R + jX 曲线",
    "CABLE CHECK": "线缆检查", "COAX TEST": "同轴测试", "CALIBRATE": "校准",
    "SETTINGS": "设置", "ABOUT": "关于", "ADVANCED": "高级", "SAVED RESULTS": "保存的结果",
    "Smith Chart": "史密斯圆图", "R + jX Chart": "R + jX 曲线", "Coax Test": "同轴测试",
    "one freq": "单频点", "charts, coax": "曲线/同轴", "START HERE": "从这里开始",
    "NEEDED": "需要", "one note per main menu entry": "主菜单每一项一条说明",
    "one note per Advanced entry": "高级菜单每一项一条说明",
    "CUSTOM VF": "自定义 VF", "BEST SWR": "最佳 SWR", "Z AT TARGET": "目标阻抗 Z",
    "2:1 WIDTH": "2:1 带宽", "BAND EDGES": "频段边缘", "TARGET (TAP TO TYPE)": "目标频率（点按输入）",
    "MODE (TAP OR PUSH)": "模式（点按或摇杆）", "SWR AT TARGET": "目标频率 SWR",
    "NOT CALIBRATED": "未校准", "NOT CALIBRATED HERE": "此处未校准", "NO DIP": "无最低点",
    "ON TARGET": "已对准", "SHORTEN": "缩短", "LENGTHEN": "加长",
    "SHORTEN ": "缩短 ", "LENGTHEN ": "加长 ",
    "FREQUENCY": "频率", "IMPEDANCE": "阻抗", "SERIES L / C": "串联 L / C",
    "SERIES L": "串联 L", "SERIES C": "串联 C", "RETURN LOSS": "回波损耗",
    "SWR METER": "SWR 表", "|Z|  PHASE  Q": "|Z|  相位  Q",
    "MARKER": "标记", "COAX TYPE": "同轴线类型", "DISTANCE TO SHORT": "到短路的距离",
    "LENGTH": "长度", "OPEN END": "末端开路", "FAR END": "远端",
    "short: a fault?": "短路：有故障？", "LOSS ON ": "损耗（",
    "LOSS AT 28 MHz": "28 MHz 损耗", "LOSS AT 146 MHz": "146 MHz 损耗",
    "CABLE LOSS": "线缆损耗", "REAL LENGTH (OPTIONAL)": "实际长度（可选）",
    "STEP 1 OF 2": "第 1 步 / 共 2 步", "STEP 2 OF 2": "第 2 步 / 共 2 步",
    "Far end of the cable:": "线缆远端：", "Now put on the far end:": "现在在远端接上：",
    "A SHORT": "短路器", "IMPEDANCE (Z0)": "阻抗 (Z0)", "Couldn't tell": "无法判断",
    "Try a longer cable, or check both ends.": "换根长一点的线，或检查两端。",
    "VELOCITY FACTOR": "速度系数", "enter a length": "输入长度",
    "LENGTH (YOURS)": "长度（实测）", "DELAY (ONE WAY)": "延时（单程）",
    "ENTER TARGET": "输入目标频率", "ENTER FREQUENCY": "输入频率",
    "CUSTOM": "自定义", "DELETE?": "删除？", "Redo it": "重做",
    "POINTS": "点数", "RANGE": "范围", "SAVED AS": "保存为", "READY BANDS": "就绪频段",
    "START": "开始", "GROUP": "分组", "SELECT": "选择",
    "HF all bands": "HF 全段", "HF ALL": "HF 全段", "VHF/UHF": "VHF/UHF",
    "LoRa / 33cm": "LoRa / 33cm", "LoRa/33cm": "LoRa / 33cm",
    "1 to 1.3 GHz": "1 至 1.3 GHz", "1 to 3 GHz": "1 至 3 GHz",
    "This band only": "仅此频段", "Custom": "自定义", "OTHER": "其他",
    "HF": "HF", "VHF / UHF": "VHF / UHF", "LoRa / ISM": "LoRa / ISM",
    "Other services": "其他业务", "Other": "其他",

    # ---- 主题 / 设置项 ----
    "Theme": "主题", "Brightness": "亮度", "Screen": "屏幕", "Normal": "正常",
    "Flipped": "翻转", "Ports on top": "端口朝上", "Jog direction": "摇杆方向",
    "Reversed": "反向", "Touch calibration": "触摸校准", "3 crosses": "3 个十字",
    "landscape": "横屏", "Back up to SD": "备份到 SD 卡", "Restore from SD": "从 SD 卡恢复",
    "Reference": "参考阻抗", "ITU region": "ITU 区域", "Generator chip": "信号源芯片",
    "Firmware update": "固件升级", "DFU mode": "DFU 模式", "About": "关于",
    "Si5351": "Si5351", "MS5351": "MS5351", "SWC5351": "SWC5351",

    # ---- 提示 / 说明文字 ----
    "Sweeping...": "扫描中...",
    "Check coax and connector": "检查同轴线和接头",
    "under 1.5 : 1": "低于 1.5:1", "under 2 : 1": "低于 2:1", "over 2 : 1": "高于 2:1",
    "Readings are rough. Press CAL to calibrate.": "读数不准，请按 校准。",
    "dip is outside": "最低点落在", "the sweep": "扫描范围外",
    "dip is ": "最低点差 ", "below target": "低于目标", "above target": "高于目标",
    "Broadband antenna, dummy load or lossy coax.": "宽带天线、假负载或有损同轴线。",
    " at low edge": "（低端）", " at high edge": "（高端）", " at ": " @ ",
    "best ": "最佳 ", " j": " j", " + j": " + j",
    "No calibration covers this frequency.": "没有校准覆盖这个频率。",
    "FREQ or tap the frequency to type one. Jog or ": "按 FREQ 或点频率可输入。摇杆或 ",
    " / + moves it, STEP sets the step. White line: best SWR seen.": " / + 调整，步进 设置步长。白线为最佳 SWR。",
    "Screw the OPEN onto PORT 1. Finger-tight is enough.": "把开路器拧到端口 1。手指拧紧即可。",
    "Screw the OPEN onto PORT 1, the connector the arrow points at. Finger-tight is enough.": "把开路器拧到端口 1（箭头指向的那个接头）。手指拧紧即可。",
    "Step 2 needs the SHORT. Check the part on PORT 1 and measure again.": "第 2 步需要短路器。确认端口 1 上的标准件后重新测量。",
    "Attach the ": "接上 ", "Swap in the ": "换上 ", " on PORT 1, then press MEASURE.": " 到端口 1，然后按 测量。",
    "OPEN and LOAD match": "开路与负载一致", "OPEN read like a LOAD": "开路读起来像负载",
    "One of them was the wrong part. Put the OPEN on PORT 1 and press REDO OPEN.": "其中一个标准件装错了。把开路器装到端口 1，按 重做开路。",
    "Put the OPEN back on PORT 1 and press REDO OPEN.": "把开路器装回端口 1，按 重做开路。",
    "That reads like ": "这读起来像 ", "an OPEN": "开路", "a SHORT": "短路", "a LOAD": "负载",
    "Step ": "第 ", " needs the ": " 步需要 ", ". Check the part on PORT 1 and measure again.": "。确认端口 1 上的标准件后重新测量。",
    "The parts are usually stamped O, S and L. A wrong part is caught at the next step.": "标准件上通常刻着 O、S、L。装错会在下一步被发现。",
    "Measured, but flash didn't keep it": "已测量，但未能写入闪存",
    "The calibration works until you switch off, but it did not save. On H4s whose chip reports 128 KB of flash, ": "校准在关机前有效，但没能保存。芯片只报告 128 KB 闪存的 H4 上，",
    "the upper flash is not guaranteed. Try once more; if it fails again, please open an issue on GitHub.": "上半部分闪存不保证可用。请再试一次；若仍失败，请在 GitHub 提 issue。",
    "Every band preset in this range now uses this calibration. Redo it only if you change cables or adapters.": "此范围内的所有频段预设现在都使用这份校准。只有更换线缆或转接件时才需重做。",
    "Community built": "社区制作", "by Dude Tested and Friends": "by Dude Tested and Friends",
    "Free and open source (GPL). Built on NanoVNA-D by DiSlord, from the original NanoVNA by edy555.": "自由开源软件 (GPL)。基于 DiSlord 的 NanoVNA-D，源自 edy555 的 NanoVNA。",
    "Text: Atkinson Hyperlegible, Braille Institute (SIL OFL). Presets: ideas from NanoAnalyzer by pcpackrat.": "字体：Atkinson Hyperlegible，Braille Institute (SIL OFL)。预设：灵感来自 pcpackrat 的 NanoAnalyzer。",
    "Enjoying DipStick? Scan to say thanks:": "喜欢 DipStick？扫码表示感谢：",
    "Buy me a coffee": "请我喝杯咖啡", "YouTube: Dude Tested": "YouTube: Dude Tested",
    "DUDE APPROVED": "DUDE 认证",
    "0.30 or more: check the coax's spec": "≥0.30：核对同轴线规格",
    "Enter both digits": "输入两位数字",
    "The 0. stays. Type two digits, then OK.": "“0.”不变。输入两位数字后按 确定。",
    "Needs a calibration first: Calibrate > HF all bands (and VHF/UHF for short cables and 146 MHz loss).": "需要先校准：校准 > HF 全段（短线和 146 MHz 损耗还需要 VHF/UHF 校准）。",
    "Most of the signal is soaked up at the far end: an antenna or load is still connected. Disconnect it and measure again.": "信号大部分被远端吸收：远端还接着天线或负载。断开后重新测量。",
    "Longer than this sweep can follow. Try again: very long runs may need to be checked in sections.": "超出本次扫描范围。请重试：很长的线缆可能需要分段检查。",
    "Connect the cable to PORT 1 and leave the far end open (nothing on it). Press COAX, tap a cable or press CUSTOM, then press MEASURE.": "把线缆接到端口 1，远端保持开路（什么都不接）。按 同轴线，点选线型或按 自定义，然后按 测量。",
    "The far end reads as a short. If it should be open, there is a short (or crushed spot) at this distance.": "远端读起来是短路。如果应该是开路，说明这个距离上有短路（或压伤点）。",
    "Length uses the coax type's velocity factor. Loss is one way, through the whole cable. TABLE: loss on every band.": "长度用的是该线型的速度系数。损耗是整根线单程的。表格：各频段损耗。",
    "Type it, then press kHz or MHz": "输入后按 kHz 或 MHz",
    "Coax Test measures a cable with its far end open, then shorted, and works out its impedance (Z0): no length or velocity factor needed.": "同轴测试分别测远端开路和短路，算出阻抗 (Z0)：不需要长度或速度系数。",
    "Know the cable's real length? Enter it with the jog or - and +, and it works out the velocity factor (VF) too. Leave it at 0 to skip. Then press NEXT.": "知道线缆的实际长度？用摇杆或 - + 输入，它也会算出速度系数 (VF)。留 0 跳过。然后按 下一步。",
    "Connect the cable to PORT 1 (CH0) and leave the far end open, with nothing on it. Then press MEASURE.": "把线缆接到端口 1 (CH0)，远端保持开路，什么都不接。然后按 测量。",
    "Put a short on the far end: a shorting plug, or the centre pin tied to the shield. Then press MEASURE.": "在远端接上短路：短路插头，或把芯线接到屏蔽层。然后按 测量。",
    "That velocity factor is unlikely (real coax is about 0.60 to 0.95): check the length you entered.": "这个速度系数不太可能（真实同轴线约 0.60 到 0.95）：检查输入的长度。",
    "Z0 comes from the open and short readings, so it needs no VF. USE VF saves this velocity factor for Cable Check.": "Z0 由开路和短路读数算出，不需要 VF。采用 VF 会把这个速度系数保存给线缆检查使用。",
    "Z0 comes from the open and short readings, so it needs no VF. Most coax is 50 or 75 ": "Z0 由开路和短路读数算出，不需要 VF。大多数同轴线是 50 或 75 ",
    "; twin-lead and ladder line are higher.": "；双芯扁平线和梯形线更高。",
    "No reading: calibrate HF all bands first (and VHF/UHF for short cables).": "无读数：先校准 HF 全段（短线还需 VHF/UHF 校准）。",
    "Most of the signal is soaked up at the far end: take the antenna or load off.": "信号大部分被远端吸收：把天线或负载取下。",
    "Too long for this sweep to measure.": "太长，超出本次扫描的测量范围。",
    "The far end doesn't read as a short. Check the short and press MEASURE again.": "远端读起来不是短路。检查短路器后重新按 测量。",
    "The far end reads as a short. Open it (if it is open, the cable has a fault) and press MEASURE again.": "远端读起来是短路。把它断开（如果本来就是开路的，说明线缆有故障）后重新按 测量。",
    "Starter calibrations let you measure now, roughly. Calibrate with your kit for real accuracy: about a minute per range.": "初始校准让你现在就能粗略测量。要用套件校准才准确：每个范围约一分钟。",
    "No calibration saved yet. Start with Calibrate: it takes about a minute and you only do it once.": "还没有保存的校准。从 校准 开始：约一分钟，只需做一次。",
    "Pick a group, then a band. Bands without a calibration go straight to the calibration steps.": "先选分组，再选频段。没有校准的频段会直接进入校准步骤。",
    "You need the OPEN, SHORT and LOAD from the kit. Takes about a minute, and every band in the range is then ready to measure.": "需要套件里的开路、短路、负载标准件。约一分钟，这个范围内所有频段就都能测了。",
    "Scanning, one band at a time...": "正在逐频段扫描...",
    "Best SWR and its frequency in MHz. Select a band to tune it. GROUP picks HF, VHF/UHF, LoRa or other.": "各频段的最佳 SWR 及频率 (MHz)。选中频段可进入调谐。分组 选择 HF、VHF/UHF、LoRa 或其他。",
    "Calibrations go to the card's DIPSTICK folder, one file per slot. Restore puts them back.": "校准数据存到卡上 DIPSTICK 文件夹，每个槽位一个文件。恢复会写回这些槽位。",
    "Must match the H4's oscillator chip (most new ones are MS5351). Wrong = bad readings above 300 MHz.": "必须与 H4 的振荡器芯片一致（新机多为 MS5351）。选错会导致 300 MHz 以上读数不准。",
    "Press twice: the screen goes dark, ready for a new firmware over USB. Switch off and on to cancel.": "按两次：屏幕变黑，等待通过 USB 刷入新固件。关机再开机可取消。",
    " for TV coax and 75 ": " 用于电视同轴和 75 ",
    " antennas. Calibrate with the usual 50 ": " 天线。照常用 50 ",
    " LOAD.": " 负载校准。",
    "IARU Region 1 Europe/Africa, 2 Americas, 3 Asia-Pacific. Sets Antenna Check MODE targets and band edges.": "IARU 1 区 欧洲/非洲，2 区 美洲，3 区 亚太。设定天线检查的模式目标和频段边缘。",
    "Use the stylus or a fingernail, not a fingertip. A fingertip gives a rough calibration, and taps then land a little off.": "用触控笔或指甲，不要用指尖。指尖校准很粗，之后点按会有偏差。",
    "CHANGE steps through each setting. Jog direction swaps what the left and right keys do.": "更改 逐个切换选项。摇杆方向 交换左右键的功能。",
    "CHANGE steps through each setting. Screen: change it if the picture is upside down.": "更改 逐个切换选项。屏幕：画面倒置时改它。",
    "CHANGE steps through each setting. Screen: pick Flipped if the picture is upside down with the ports on top.": "更改 逐个切换选项。屏幕：端口朝上时画面倒置就选 翻转。",
    "COMPARE lays the saved curve under a live sweep of the same band. The newest 10 are kept.": "对比 把保存的曲线叠在同一频段的实时扫描下。只保留最新 10 条。",
    "Nothing saved yet. In Antenna Check, press SAVE to keep a result to compare against later.": "还没有保存。在天线检查里按 保存，把结果留作以后对比。",
    "Outside this band's sweep": "超出本频段的扫描范围",
    "Too low: 10 kHz or more": "太低：不能低于 10 kHz",
    "Too high for this unit": "超出本机频率上限",
    "Too high for the H4": "超出 H4 频率上限",
    "until RELEASED": "直到松开",
    "press again": "再按一次",
    "open, short, load": "开路、短路、负载",
    "ONE WAY": "单程",
    "S11 ": "S11 ",
    " PORT 2 is not used": " 端口 2 未使用",
    " top right": " 右上角",
    "PORT 1": "端口 1", "PORT 2": "端口 2", "PORT 1 ": "端口 1 ",
    "   VF ": "   VF ",
    " MHz": " MHz", " kHz": " kHz", " Hz": " Hz", " dB": " dB",
    " uH": " uH", " nH": " nH", " nF": " nF", " pF": " pF", " ns": " ns",
    " ft": " ft", " m": " m", "50 ": "50 ", "75 ": "75 ",
    " ft": " ft", "/100ft": "/100ft", "/100m": "/100m",
    "2:1": "2:1", "1.5": "1.5", "3+": "3+", "MHz": "MHz", "ft": "ft", "0.": "0.",
    "  ": "  ", "   ": "   ", "   \n": "   \n",

    # ---- 其余提示 / 说明 ----
    "Measuring...": "测量中...",
    "Far end loaded": "远端带载",
    "IMPORTED": "已导入",
    "FROM SD": "来自 SD",
    "SLOT ": "槽位 ",
    "CALIBRATE ": "校准 ",
    "STEP ": "步骤 ",
    " OF 3": " / 3",
    " open, short, load": "，开路、短路、负载",
    "Region 1": "1 区", "Region 2": "2 区", "Region 3": "3 区",
    "Air \\x80 Marine \\x80 GMRS \\x80 CB": "航空 \\x80 海事 \\x80 GMRS \\x80 CB",
    "Free and open source (GPL). Experimental build for the original NanoVNA-F, using its maker's published drivers (BH5HNU); DipStick was built on NanoVNA-D by DiSlord, from the original NanoVNA by edy555.":
        "自由开源软件 (GPL)。原版 NanoVNA-F 的实验构建，使用厂商公布的驱动 (BH5HNU)；DipStick 基于 DiSlord 的 NanoVNA-D，源自 edy555 的 NanoVNA。",
    "Free and open source (GPL). Experimental build of the NanoVNA-F V2 port for the NanoVNA-F V3; DipStick was built on NanoVNA-D by DiSlord, from the original NanoVNA by edy555.":
        "自由开源软件 (GPL)。把 NanoVNA-F V2 移植用于 NanoVNA-F V3 的实验构建；DipStick 基于 DiSlord 的 NanoVNA-D，源自 edy555 的 NanoVNA。",
    "Free and open source (GPL). This port is its own firmware for the NanoVNA-F V2; DipStick was built on NanoVNA-D by DiSlord, from the original NanoVNA by edy555.":
        "自由开源软件 (GPL)。本移植是 NanoVNA-F V2 的独立固件；DipStick 基于 DiSlord 的 NanoVNA-D，源自 edy555 的 NanoVNA。",
    "Free and open source (GPL). This port runs on the NanoVNA V2 firmware (nanovna-v2); DipStick was built on NanoVNA-D by DiSlord, from the original NanoVNA by edy555.":
        "自由开源软件 (GPL)。本移植运行在 NanoVNA V2 固件 (nanovna-v2) 上；DipStick 基于 DiSlord 的 NanoVNA-D，源自 edy555 的 NanoVNA。",
    "Big SWR at your target, best SWR, 2:1 width and a trim hint for the chosen band.":
        "目标频率处的大号 SWR、最佳 SWR、2:1 带宽和所选频段的修剪提示。",
    "Best SWR in every band of a group, one sweep each. Good for multiband antennas.":
        "组内每个频段的最佳 SWR，一次一频段。适合多频段天线。",
    "One frequency, live: SWR, impedance and L or C. For adjusting a tuner, a whip or a match.":
        "单频点实时显示：SWR、阻抗和 L 或 C。用于调天调、鞭状天线或匹配网络。",
    "SWR across the band with a marker. Jog moves it, tap the chart to jump.":
        "带标记的频段 SWR 曲线。摇杆移动标记，点图表可跳转。",
    "Length, loss and open or shorted far end of a coax run. Leave the far end open.":
        "同轴线缆的长度、损耗和远端开路/短路状态。远端要保持开路。",
    "Results you saved in Antenna Check. Lay one over a live sweep to see what changed.":
        "天线检查里保存的结果。叠在实时扫描上对比，看有什么变化。",
    "Step-by-step open, short and load calibration on PORT 1.":
        "端口 1 上分步完成开路、短路、负载校准。",
    "The Smith and R + jX charts and Coax Test, for when you want more than SWR.":
        "史密斯圆图、R + jX 曲线和同轴测试：不止看 SWR 时用。",
    "Theme, brightness, screen orientation, jog direction, touch calibration and SD backup.":
        "主题、亮度、屏幕方向、摇杆方向、触摸校准和 SD 卡备份。",
    "Impedance on the Smith chart, with the 2:1 circle and a marker.":
        "史密斯圆图上的阻抗，带 2:1 圆和标记。",
    "Resistance and reactance across the band, with a marker.":
        "频段上的电阻和电抗曲线，带标记。",
    "A cable's impedance (Z0) from open and shorted readings, and its VF if you know the length.":
        "由开路和短路读数算出线缆阻抗 (Z0)，知道长度时也能算出 VF。",
    " saved": " 已保存",
    "COMPARE #": "对比 #",
    "was ": "原为 ",
    "NO CAL: readings are rough": "未校准：读数不准",
    "Jog moves the marker. Push: next chart": "摇杆移动标记，按压切换下一张",
    "NanoVNA-F V3 port ": "NanoVNA-F V3 移植 ",
    "NanoVNA-F port ": "NanoVNA-F 移植 ",
    "NanoVNA-F V2 Rev.C ": "NanoVNA-F V2 Rev.C ",
    "NanoVNA-F V2 port ": "NanoVNA-F V2 移植 ",
    " \\x80 V2_2 / SAA-2N port": " \\x80 V2_2 / SAA-2N 移植",
    " \\x80 NanoVNA-D 1.2.52": " \\x80 NanoVNA-D 1.2.52",
    "measuring": "测量中",
}

# 帮助文本里的标题（# 开头的第一行）需要单独翻译
HELP_TITLES = {
    "#ADVANCED": "#高级",
    "#GETTING AROUND": "#操作方式",
    "#FIRST TIME": "#第一次使用",
    "#ANTENNA CHECK": "#天线检查",
    "#TARGET AND MODE": "#目标与模式",
    "#TRIMMING": "#修剪",
    "#KEYS": "#按键",
    "#MULTI-BAND SCAN": "#多频段扫描",
    "#COAX TEST": "#同轴测试",
    "#TUNE MODE": "#调谐模式",
    "#CABLE CHECK": "#线缆检查",
    "#CHARTS": "#曲线",
    "#SAVED RESULTS": "#保存的结果",
    "#SETTINGS": "#设置",
    "#ITU REGION": "#ITU 区域",
    "#TOUCH CALIBRATION": "#触摸校准",
    "#SD CARD": "#SD 卡",
    "#TITLE": "#标题",
}


def all_help_text():
    # 帮助页故意写得短：汉字字形很占单片机 flash（每多一个不同的字就要多一份 11px+13px 点阵）
    return {
        "#ADVANCED\nThe screens here go further than SWR: the Smith chart and R + jX across the band, each with a marker, and Coax Test for a cable's impedance.\n":
            "#高级\n史密斯圆图、R + jX 曲线（带标记）和同轴测试（测线缆阻抗）。\n",
        "Nothing here is needed to check an antenna. Antenna Check does that. Hold the push, or press MENU, to return to the main menu.":
            "查天线不用这里，用天线检查。长按摇杆或按 菜单 返回。",
        "#GETTING AROUND\nThe left and right keys move (hold one to keep going), the middle key opens. Hold the middle key to go back. Where a screen says jog, it means those keys.\n":
            "#操作\n左右键移动（可按住），中间键打开，长按返回。屏幕里的“摇杆”就是这些键。\n",
        "You can also tap rows and the keys along the bottom. Tap a title with a ? for its help page.\n":
            "也可点列表项和底部按键，带 ? 的标题可看帮助。\n",
        "#GETTING AROUND\nRoll the jog to move (hold it to keep going), push it to open. Hold the push to go back. You can also tap rows and the keys along the bottom. Tap a title with a ? for its help page.\n":
            "#操作\n滚摇杆移动（可按住），按压打开，长按返回。也可点列表项和底部按键，带 ? 的标题可看帮助。\n",
        "#FIRST TIME\nCalibrate once per range with the OPEN, SHORT and LOAD from the box. Until then no reading can be trusted.":
            "#初次使用\n每个范围用开路、短路、负载校准一次，否则读数不可信。",
        "#FIRST TIME\nCalibrate once per range with the OPEN, SHORT and LOAD from the box. Until then the built-in STARTER calibrations give rough readings.":
            "#初次使用\n每个范围用开路、短路、负载校准一次。此前内置初始校准只给粗略读数。",
        "#ANTENNA CHECK\nThe big number is the SWR at your TARGET, rated GOOD / OK / HIGH and with up to five squares. BEST SWR is the lowest point of the sweep and where it is.\n":
            "#天线检查\n大数字是目标频率处 SWR（好/可以/高，最多五格）。最佳 SWR 是扫描最低点及其频率。\n",
        "#TARGET AND MODE\nMODE is what you'll use the band for (CW, DIGITAL, SSB, AM, FM). TARGET moves to the middle of that part of the band plan for your ITU region (Settings).\n":
            "#目标与模式\n模式 = 频段用途（等幅报/数据/SSB/AM/FM）。目标 移到 ITU 区域（设置）对应波段规划的中段。\n",
        "Push the jog or tap MODE for the next mode. Roll the jog to nudge the TARGET, or tap it to type an exact frequency; RESET there puts it back.\n":
            "压摇杆或点 模式 换下一个。滚摇杆微调目标，点它可输入频率，复位 恢复。\n",
        "#TRIMMING\nSHORTEN: the dip is below your target, so the antenna is too long. LENGTHEN: it is too short.\n":
            "#修剪\n缩短：最低点低于目标（天线太长）。加长：太短。\n",
        "#KEYS\nThe arrows step bands, BAND opens the list, SAVE keeps the result to compare later.":
            "#按键\n左右箭头换频段，频段 打开列表，保存 留结果供对比。",
        "#MULTI-BAND SCAN\nSweeps every band of a group, one at a time, and shows the best SWR and its frequency in each. Good for fan dipoles, EFHWs and verticals.\nGROUP picks HF, VHF/UHF, LoRa or other services. Select a band to open it in Antenna Check.":
            "#多频段扫描\n逐个扫组内频段，显示各自最佳 SWR 和频率。适合多频段天线。\n分组 选 HF/VHF/UHF/LoRa/其他。选中频段可在天线检查打开。",
        "#COAX TEST\nMeasures a cable's impedance (Z0) and, if you know its real length, its velocity factor (VF). Handy for unmarked coax and home-made lines.\n":
            "#同轴测试\n测线缆阻抗 (Z0)，知道长度时还算出速度系数 (VF)。适合无标记同轴线和自制线。\n",
        "Measure with the far end open, then shorted: Z0 = square root of (Z open x Z short), so it needs no length or VF. Needs the HF calibration (and VHF/UHF for short cables).\n":
            "远端开路测一次、短路测一次：Z0 = √(Z开×Z短)，不需要长度或 VF。需 HF 校准（短线需 VHF/UHF）。\n",
        "USE VF saves the measured VF as Cable Check's custom VF.":
            "采用 VF 把测得的 VF 存为线缆检查的自定义 VF。",
        "#TUNE MODE\nOne frequency, measured live: for adjusting a tuner, a matching network or a whip while you watch.\n":
            "#调谐模式\n单频点实时测量，边看边调天调、匹配网络或鞭状天线。\n",
        "FREQ (or tap the frequency) to type one in. The jog and ": "按 频率 或点频率输入。摇杆和 ",
        " / + move it by the STEP. The white line on the meter is the best SWR seen since you arrived.":
            " / + 按步进移动。白线是见过的最佳 SWR。",
        "#CABLE CHECK\nConnect the coax to PORT 1 with the far end open (nothing on it). Press COAX, tap a cable or press CUSTOM, then press MEASURE.\n":
            "#线缆检查\n同轴线接端口 1，远端开路（不接东西）。按 同轴线 选线型或 自定义，再按 测量。\n",
        "Length comes from the coax's velocity factor, so the right type matters.\n":
            "长度取决于线型的速度系数，选对线型很重要。\n",
        "Loss is one way through the whole run: on the band you last used, and for every band under TABLE. The LoRa rows need a LoRa / 33cm calibration.\n":
            "损耗是整根线单程的：按上次频段显示，表格里是各频段。LoRa 行需 LoRa / 33cm 校准。\n",
        "If the far end reads as a SHORT, the length shown is the distance to it: look for a short or a crushed spot there.":
            "远端若是短路，显示长度就是到短路点的距离。",
        "#CHARTS\nSWR, Smith and R + jX across the band. Roll the jog to move the marker or tap the chart; its readings are at the top.\nPush the jog or press CHART for the next chart. The arrows step bands.\n":
            "#曲线\nSWR、史密斯、R + jX 曲线。滚摇杆或点图表移动标记，读数在顶部。\n压摇杆或按 曲线 换图，左右箭头换频段。\n",
        "On the Smith chart the green circle is SWR 2:1: inside it is under 2.":
            "史密斯圆图的绿圈是 SWR 2:1，圈内低于 2。",
        "#SAVED RESULTS\nResults you saved in Antenna Check. Select one to lay its curve under a live sweep and see what your last change did.":
            "#保存的结果\n天线检查里保存的结果。选一个叠在实时扫描下，对比改动效果。",
        "#SETTINGS\nReference 75 ": "#设置\n参考阻抗 75 ",
        " is for TV coax and 75 ": " 用于电视同轴和 75 ",
        " antennas: SWR and the Smith chart are worked out against 75 ": " 天线：SWR 与史密斯圆图按 75 ",
        ". Calibrate with your normal 50 ": " 计算。仍用 50 ",
        " LOAD as usual.\n": " 负载校准。\n",
        "#ITU REGION\nPicks the IARU band plan for Antenna Check MODE targets and for band edges that differ by region (40m, 80m, 160m, 2m, 70cm). Region 2 is the Americas default.\n":
            "#ITU 区域\n选择 IARU 波段规划，决定天线检查的模式目标和区域相关的频段边缘。默认 2 区（美洲）。\n",
        "#TOUCH CALIBRATION\nUse the stylus or a fingernail, not a fingertip, or taps land a little off.\n":
            "#触摸校准\n用触控笔或指甲，不要用指尖，否则点按有偏差。\n",
        "#SD CARD\nBack up to SD copies every calibration to the card's DIPSTICK folder.":
            "#SD 卡\n备份到 SD 卡 把所有校准复制到卡上的 DIPSTICK 文件夹。",
    }


def _table():
    """把所有映射整理成「C 源码里的字面量形式」的键值表：
    真实换行 → \\n，真实制表符 → \\t（源码里是转义写法）。"""
    t = {}
    for k, v in list(TR.items()) + list(all_help_text().items()):
        t[k.replace("\n", "\\n").replace("\t", "\\t")] = v
    # 帮助标题：只换 # 后面的那一小段
    for k, v in HELP_TITLES.items():
        t[k] = v
    return t


def apply():
    tab = _table()
    changed = 0
    for f in FILES:
        p = os.path.join(HERE, f)
        src = io.open(p, encoding="utf-8").read()
        out = []
        i, n = 0, len(src)
        while i < n:
            ch = src[i]
            # 跳过注释和字符常量：注释里出现一个引号（例如 // "until RELEASED"）会让
            # 朴素的引号扫描错位，后面的字符串就都漏掉了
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
                # 读一整条字符串字面量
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


def _literals(src):
    """按 C 语法扫出字符串字面量（跳过注释/字符常量），返回 [(位置, 内容), ...]。"""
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


def report():
    seen = set()
    for f in FILES:
        src = io.open(os.path.join(HERE, f), encoding="utf-8").read()
        for ln, t in _literals(src):
            if len(t) < 2 or t in seen:
                continue
            if all(ord(c) < 128 for c in t) and any(c.isalpha() for c in t):
                seen.add(t)
                print("%s:%d | %s" % (f.split("/")[-1], ln, t))


def chars():
    s = set()
    for v in list(TR.values()) + list(all_help_text().values()):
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
