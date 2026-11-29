#!/usr/bin/env python3
"""
Generate an OpenCore config.plist snippet for HP 15s-fq2xxx (Realtek RTL8821CE Wi-Fi + 0bda:b00e BT)
and optionally patch a full Sample.plist so `ocvalidate` can verify every entry.
"""

import argparse
import plistlib
from pathlib import Path

NVRAM_GUID = "7C436110-AB2A-4BBB-A880-FE41995C9F82"

KEXT_ENTRIES = [
    {
        "Arch": "x86_64",
        "BundlePath": "AMFIPass.kext",
        "Comment": "AMFIPass 1.4.1 (after Lilu.kext, for Sonoma/Sequoia legacy Wi-Fi stack)",
        "Enabled": True,
        "ExecutablePath": "Contents/MacOS/AMFIPass",
        "MaxKernel": "",
        "MinKernel": "23.0.0",
        "PlistPath": "Contents/Info.plist",
    },
    {
        "Arch": "x86_64",
        "BundlePath": "IOSkywalkFamily.kext",
        "Comment": "Legacy IOSkywalkFamily for AirPort_RTW88 (Sequoia 15.x)",
        "Enabled": True,
        "ExecutablePath": "Contents/MacOS/IOSkywalkFamily",
        "MaxKernel": "",
        "MinKernel": "23.0.0",
        "PlistPath": "Contents/Info.plist",
    },
    {
        "Arch": "x86_64",
        "BundlePath": "IO80211FamilyLegacy.kext",
        "Comment": "Legacy IO80211FamilyLegacy (after IOSkywalkFamily.kext)",
        "Enabled": True,
        "ExecutablePath": "Contents/MacOS/IO80211FamilyLegacy",
        "MaxKernel": "",
        "MinKernel": "23.0.0",
        "PlistPath": "Contents/Info.plist",
    },
    {
        "Arch": "x86_64",
        "BundlePath": "AirPort_RTW88.kext",
        "Comment": "AirPort_RTW88 2.0.1 for RTL8821CE (10ec:c821)",
        "Enabled": True,
        "ExecutablePath": "Contents/MacOS/AirPort_RTW88",
        "MaxKernel": "",
        "MinKernel": "23.0.0",
        "PlistPath": "Contents/Info.plist",
    },
    {
        "Arch": "x86_64",
        "BundlePath": "BlueToolFixup.kext",
        "Comment": "BlueToolFixup 2.7.2 (after Lilu.kext)",
        "Enabled": True,
        "ExecutablePath": "Contents/MacOS/BlueToolFixup",
        "MaxKernel": "",
        "MinKernel": "21.0.0",
        "PlistPath": "Contents/Info.plist",
    },
    {
        "Arch": "x86_64",
        "BundlePath": "RTLBluetoothFirmware.kext",
        "Comment": "RTL8821C (0bda:b00e) USB Bluetooth firmware loader",
        "Enabled": True,
        "ExecutablePath": "Contents/MacOS/RTLBluetoothFirmware",
        "MaxKernel": "",
        "MinKernel": "21.0.0",
        "PlistPath": "Contents/Info.plist",
    },
]

BLOCK_ENTRIES = [
    {
        "Arch": "x86_64",
        "Comment": "Allow downgraded IOSkywalkFamily.kext on Sonoma 14.4+ / Sequoia 15.x",
        "Enabled": True,
        "Identifier": "com.apple.iokit.IOSkywalkFamily",
        "MaxKernel": "",
        "MinKernel": "23.0.0",
        "Strategy": "Exclude",
    }
]

NVRAM_ADD_BT_KEYS = {
    "bluetoothExternalDongleFailed": b"\x00",
    "bluetoothInternalControllerInfo": b"\x00" * 14,
}

NVRAM_DELETE_BT_KEYS = [
    "bluetoothExternalDongleFailed",
    "bluetoothInternalControllerInfo",
    "bluetoothHostControllerSwitchBehavior",
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", type=Path, help="Path to OpenCore Sample.plist to patch for ocvalidate")
    ap.add_argument("--out-patched", type=Path, help="Output path for patched Sample.plist")
    ap.add_argument("--out-snippet", type=Path, required=True, help="Output path for snippet plist")
    args = ap.parse_args()

    snippet = {
        "Kernel": {
            "Add": KEXT_ENTRIES,
            "Block": BLOCK_ENTRIES,
        },
        "NVRAM": {
            "Add": {
                NVRAM_GUID: NVRAM_ADD_BT_KEYS,
            },
            "Delete": {
                NVRAM_GUID: NVRAM_DELETE_BT_KEYS,
            },
        },
    }
    args.out_snippet.parent.mkdir(parents=True, exist_ok=True)
    with args.out_snippet.open("wb") as f:
        plistlib.dump(snippet, f, sort_keys=False)

    if args.sample and args.out_patched:
        with args.sample.open("rb") as f:
            cfg = plistlib.load(f)

        # Remove Sample.plist warning keys if present
        cfg.pop("#WARNING - 1", None)
        cfg.pop("#WARNING - 2", None)
        cfg.pop("#WARNING - 3", None)
        cfg.pop("#WARNING - 4", None)

        kernel_add = cfg.setdefault("Kernel", {}).setdefault("Add", [])
        kernel_add.extend(KEXT_ENTRIES)

        kernel_block = cfg["Kernel"].setdefault("Block", [])
        kernel_block.extend(BLOCK_ENTRIES)

        nvram_add = cfg.setdefault("NVRAM", {}).setdefault("Add", {}).setdefault(NVRAM_GUID, {})
        nvram_add.update(NVRAM_ADD_BT_KEYS)

        nvram_del = cfg.setdefault("NVRAM", {}).setdefault("Delete", {}).setdefault(NVRAM_GUID, [])
        for k in NVRAM_DELETE_BT_KEYS:
            if k not in nvram_del:
                nvram_del.append(k)

        args.out_patched.parent.mkdir(parents=True, exist_ok=True)
        with args.out_patched.open("wb") as f:
            plistlib.dump(cfg, f, sort_keys=False)


if __name__ == "__main__":
    main()
