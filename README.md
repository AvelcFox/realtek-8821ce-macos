# Realtek RTL8821CE Wi-Fi + RTL8821C (0bda:b00e) Bluetooth for macOS Sequoia 15.x

Комплект драйверов и конфигурации OpenCore 1.0.8+ для комбо-модуля Realtek на ноутбуке HP Laptop 15s-fq2xxx (плата `87FE`, Tiger Lake-U):

- **Wi-Fi (PCIe `10ec:c821`):** `AirPort_RTW88.kext` v2.0.1 (из [Realtek-AirPort-Family 1.0.1](https://github.com/xnoah222/Realtek-AirPort-Family/releases/tag/1.0.1)) + Legacy Stack (`AMFIPass.kext`, `IOSkywalkFamily.kext`, `IO80211FamilyLegacy.kext`).
- **Bluetooth (USB `0bda:b00e`):** `RTLBluetoothFirmware.kext` (IOKit-загрузчик прошивки `rtl8821c_fw.bin` + `rtl8821c_config.bin` по протоколу Linux `drivers/bluetooth/btrtl.c`) + `BlueToolFixup.kext` (`2.7.2`).

## Порядок интеграции в OpenCore (`EFI/OC/config.plist`)

1. Скопировать все кексты из `Kexts/` в `/boot/efi/EFI/OC/Kexts/` (при наличии `Lilu.kext` 1.7.2+ и `VirtualSMC.kext` 1.3.8+).
2. В `Kernel -> Add` добавить в следующем порядке (строго **после** `Lilu.kext`):
   1. `AMFIPass.kext` (`MinKernel = 23.0.0`)
   2. `IOSkywalkFamily.kext` (`MinKernel = 23.0.0`)
   3. `IO80211FamilyLegacy.kext` (`MinKernel = 23.0.0`) — внутренний `AirPortBrcmNIC.kext` добавлять не нужно.
   4. `AirPort_RTW88.kext` (`MinKernel = 23.0.0`)
   5. `BlueToolFixup.kext` (`MinKernel = 21.0.0`)
   6. `RTLBluetoothFirmware.kext` (`MinKernel = 21.0.0`)
3. В `Kernel -> Block` заблокировать системный `com.apple.iokit.IOSkywalkFamily`:
   - `Identifier`: `com.apple.iokit.IOSkywalkFamily`
   - `MinKernel`: `23.0.0`
   - `Strategy`: `Exclude`
   - `Enabled`: `true`
4. В `NVRAM -> Delete -> 7C436110-AB2A-4BBB-A880-FE41995C9F82` добавить ключи:
   - `bluetoothExternalDongleFailed`
   - `bluetoothInternalControllerInfo`
   - `bluetoothHostControllerSwitchBehavior`
5. Убедиться, что `SecureBootModel = Disabled` и `csr-active-config = 03080000` (уже включены).

Готовые XML/plist фрагменты находятся в `config-realtek-snippet.plist`.
