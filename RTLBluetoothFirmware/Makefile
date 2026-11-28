SDKROOT := $(shell xcrun --sdk macosx --show-sdk-path)
CXX     := $(shell xcrun --find clang++)
CC      := $(shell xcrun --find clang)

KEXT    = RTLBluetoothFirmware.kext
BUNDLE  = $(KEXT)/Contents
BINARY  = $(BUNDLE)/MacOS/RTLBluetoothFirmware
GEN     = RTLFirmwareData.hpp
OBJS    = RTLBluetoothFirmware.o kmod_info.o

COMMON  = -arch x86_64 \
          -isysroot $(SDKROOT) \
          -mmacosx-version-min=12.0 \
          -mkernel \
          -DKERNEL -DKERNEL_PRIVATE -DDRIVER_PRIVATE -DAPPLE -DNeXT \
          -I$(SDKROOT)/System/Library/Frameworks/Kernel.framework/Headers \
          -O2 -Wall

CXXFLAGS = $(COMMON) -std=gnu++14 -fno-exceptions -fno-rtti -fapple-kext
CFLAGS   = $(COMMON)

LDFLAGS  = -arch x86_64 \
           -isysroot $(SDKROOT) \
           -mmacosx-version-min=12.0 \
           -fapple-kext \
           -Xlinker -kext \
           -nostdlib \
           -lkmodc++ \
           -lkmod \
           -lcc_kext

.PHONY: all clean

all: $(BINARY)
	@codesign --force --sign - $(KEXT) 2>/dev/null || true
	@echo ">>> Built $(KEXT)"

$(GEN): embed_firmware.py
	python3 embed_firmware.py

RTLBluetoothFirmware.o: RTLBluetoothFirmware.cpp RTLBluetoothFirmware.hpp $(GEN)
	$(CXX) $(CXXFLAGS) -c -o $@ RTLBluetoothFirmware.cpp

kmod_info.o: kmod_info.c
	$(CC) $(CFLAGS) -c -o $@ kmod_info.c

$(BINARY): $(OBJS) Info.plist
	@mkdir -p $(BUNDLE)/MacOS
	cp Info.plist $(BUNDLE)/Info.plist
	$(CXX) $(LDFLAGS) -o $@ $(OBJS)
	@file $@
	@nm -arch x86_64 $@ | grep -E "_kmod_info|__realmain|__antimain"

clean:
	rm -rf $(KEXT) $(GEN) $(OBJS)
