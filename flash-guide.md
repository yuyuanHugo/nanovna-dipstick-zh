# NanoVNA-H4 Chinese firmware · Flashing guide

For the **4" NanoVNA-H4** (TARGET=F303) only. Do not flash on the 2.8" NanoVNA-H,
NanoVNA-F/F V2/F V3 or other models.
Chinese: [刷机说明.md](刷机说明.md)

## 1. Back up the original firmware first (recommended)

1. Get `dfu-util` (Windows: the `dfu-util.exe` in the upstream H4 Windows kit,
   <https://github.com/HamRadioDude/NanoVNA-DipStick/releases>; Linux: `sudo apt install dfu-util`)
2. Put the H4 into DFU mode: **switch off, hold the jog button, switch on**; the screen stays dark
3. Check the connection: `dfu-util -l` should show `0483:df11` and `/0x08000000/...`
   (If Windows does not see it, install the WinUSB driver for `STM32 BOOTLOADER` with [Zadig](https://zadig.akeo.ie/))
4. Back up the whole 256 KB:
   ```
   dfu-util -d 0483:df11 -a 0 -s 0x08000000:262144 -U h4-backup.bin
   ```
   The file must be exactly **262,144 bytes** (firmware + config + factory calibration). Keep a copy.
5. Restore the stock firmware:
   ```
   dfu-util -d 0483:df11 -a 0 -s 0x08000000:leave -D h4-backup.bin
   ```

> Upstream DT-1.16 has a known issue (issue #127): flashing it over the stock firmware erases
> the factory calibration. Back up first. STM32CubeProgrammer is not recommended for the backup
> (some H4 chips report only 64/128 KB and it will not read the full image).

## 2. Flash the Chinese firmware

1. Put the H4 into DFU mode again
2. Run:
   ```
   dfu-util -d 0483:df11 -a 0 -s 0x08000000:leave -D NanoVNA-H4_Chinese_DT-1.16-zh.bin
   ```
3. Wait for `Download complete`; the unit restarts
4. Settings → About should show `DT-1.16 中文版`
