# NanoVNA-H 中文精简版 · 刷机说明

适配 **2.8 寸 NanoVNA-H**（STM32F072，128 KB Flash，TARGET=F072）。
**不要**刷 4 寸 NanoVNA-H4 的中文固件（那个是 F303 / 256 KB 布局，刷到 H 上会报
`Last page ... is not writeable`，是不兼容，不是机器坏了）。

DFU 里如果显示 `/0x08000000/064*0002Kg`（64 页 × 2 KB = 128 KB），就是 H；H4 通常显示
`128*0002Kg`。两者的固件不能混用。

## 一、先备份原机固件（建议）

1. 准备 `dfu-util`：Windows 可用上游 Windows kit 里的 `dfu-util.exe`
   （<https://github.com/HamRadioDude/NanoVNA-DipStick/releases>）；Linux：`sudo apt install dfu-util`
2. H 进入 DFU 模式：**关机 → 按住摇杆（按压）不松手 → 开机**，屏幕黑屏即是 DFU
3. 确认连接：`dfu-util -l`，应看到 `0483:df11` 与 `/0x08000000/064*0002Kg`
   （Windows 认不到时：用 [Zadig](https://zadig.akeo.ie/) 给 `STM32 BOOTLOADER` 装 WinUSB 驱动）
4. 备份整片 **128 KB**（H 是 128 KB，不是 H4 的 256 KB）：
   ```
   dfu-util -d 0483:df11 -a 0 -s 0x08000000:131072 -U h-backup.bin
   ```
   文件应正好 **131,072 字节**，里面含原固件、配置和校准。多存一份。
5. 刷回原版：
   ```
   dfu-util -d 0483:df11 -a 0 -s 0x08000000:leave -D h-backup.bin
   ```

## 二、刷入中文精简版

1. H 再进 DFU 模式（关机 → 按住摇杆开机）
2. 执行（文件名按实际改）：
   ```
   dfu-util -d 0483:df11 -a 0 -s 0x08000000:leave -D NanoVNA-H_Lite-0.16-zh.bin
   ```
3. 看到 `Download done` / `File downloaded successfully` 后自动重启
4. 到 **设置 → 关于**，版本应显示 **Lite 0.16-zh**；主菜单为中文

## 三、这个精简版包含什么

为了把中文字库塞进 H 只有 96 KB 的程序空间，并让界面简单，这版只保留：

- **天线检查**：目标频率、SWR、最佳 SWR、目标阻抗、剪短/加长提示、频段内 SWR 小曲线
- **调谐模式**：单频点大号 SWR、频率步进、阻抗、SWR 表
- **SWR 曲线**：频段内曲线 + 标记
- **校准**：HF 全段 / VHF/UHF / LoRa/33cm / ADS-B 四个范围，开路-短路-负载
- **设置**：屏幕方向、旋钮方向、开机页面、ITU 区域、PC 连接（USB/串口）、触摸校准、固件升级、关于
- **关于**

去掉的功能：

- HF 总览、线缆检查、同轴测试、史密斯圆图（H 原版精简版里的这些页面）
- 设置里的「信号源」芯片选择
- **SD 卡支持**（FatFs 一并去掉；H 上的校准本来就存在内部闪存，不受影响）

中文用 Noto Sans CJK SC 生成的字形表：小字 11 px、大字 20 px 两档，每档只收该档实际用到的字，
2-bit 灰度。大字只有菜单/状态等少量字，小字覆盖界面全部汉字。

## 四、校准

刷完先校准：**菜单 → 校准**，选 **HF 全段**，按屏幕提示接开路(OPEN)、短路(SHORT)、负载(LOAD)，
每步按「测量」。做完一个范围约一分钟；VHF/UHF 同理。校准数据仍在内部闪存里，关机不丢。

## 五、自己编译

```bash
# 需要 arm-none-eabi-gcc
make -j8 TARGET=F072     # 生成 build/H.bin
```

- 英文→中文映射：`tools/dtl_zh.py`
- 用到的汉字：`tools/dtl_chars.py` → `tools/zh_lite_small_chars.txt` / `tools/zh_lite_big_chars.txt`
- 中文字形表生成：`tools/dtl_fonts_zh.py`（输出 `vna_modules/dtl_cjk_fonts.c`）
- 模拟器：`tools/sim/dtl_sim.c`（在 `tools/sim/` 下 `gcc -O1 -w -o dtl_sim dtl_sim.c -lm`）
- 当前占用约 90.9 KB / 98.3 KB，余约 7.4 KB
