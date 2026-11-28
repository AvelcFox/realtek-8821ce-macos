// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

/*
 * RTLBluetoothFirmware.hpp
 *
 * Firmware loader for the Realtek RTL8821C (0x0BDA:0xB00E) Bluetooth
 * USB controller on macOS 12+ (OpenCore hackintosh).
 *
 * Protocol mirrors Linux drivers/bluetooth/btrtl.c + btusb.c.
 */

#include <IOKit/IOService.h>
#include <IOKit/IOLib.h>
#include <IOKit/IOWorkLoop.h>
#include <IOKit/IOCommandGate.h>
#include <IOKit/IOBufferMemoryDescriptor.h>
#include <IOKit/usb/IOUSBHostDevice.h>
#include <IOKit/usb/IOUSBHostInterface.h>
#include <IOKit/usb/IOUSBHostPipe.h>
#include <libkern/OSByteOrder.h>

#define DRV "RTLBluetoothFirmware"

// Standard HCI opcodes
#define HCI_OP_READ_LOCAL_VERSION   0x1001

// Realtek vendor HCI opcodes (from btrtl.c)
#define RTL_OP_READ_ROM_VERSION     0xFC6D
#define RTL_OP_DOWNLOAD_FW          0xFC20
#define RTL_OP_DROP_FW              0xFC66

// HCI event codes
#define HCI_EVT_COMMAND_COMPLETE    0x0E
#define HCI_EVT_COMMAND_STATUS      0x0F

// Realtek firmware constants (from btrtl.c)
#define RTL_FRAG_LEN                252
#define RTL_EPATCH_HEADER_LEN       14
#define RTL_EXT_SIG_LEN             4
#define RTL8821C_PROJECT_ID         10

// ROM-mode identity of RTL8821C (btrtl.c: IC_INFO(RTL_ROM_LMP_8821A, 0xc, 0x8, HCI_USB))
#define RTL8821C_ROM_LMP_SUBVER     0x8821
#define RTL8821C_ROM_HCI_REV        0x000C
#define RTL8821C_ROM_HCI_VER        0x08

// USB HCI command channel (Bluetooth Core spec Vol 4 Part B)
#define HCI_CTRL_REQ_TYPE           0x20
#define HCI_CTRL_REQ                0x00
#define HCI_CTRL_TIMEOUT_MS         2000

// Event-read tuning
#define EVT_BUF_CAP                 64
#define EVT_TIMEOUT_MS              1500
#define EVT_MAX_ATTEMPTS            6

#pragma pack(push, 1)

struct RtlLocalVersion {
    uint8_t  hciVer;
    uint16_t hciRev;
    uint8_t  lmpVer;
    uint16_t manufacturer;
    uint16_t lmpSubver;
};

#pragma pack(pop)

class RTLBluetoothFirmware : public IOService {
    OSDeclareDefaultStructors(RTLBluetoothFirmware)

public:
    bool    start(IOService *provider)  override;
    void    stop(IOService *provider)   override;
    void    free()                      override;

private:
    IOUSBHostDevice          *m_device         = nullptr;
    IOUSBHostInterface       *m_interface      = nullptr;
    IOUSBHostPipe            *m_intInPipe      = nullptr;
    IOBufferMemoryDescriptor *m_evtBuf         = nullptr;
    bool                      m_evtBufPrepared = false;
    uint32_t                  m_evtMaxPacket   = 16;

    IOWorkLoop               *m_workLoop       = nullptr;
    IOCommandGate            *m_cmdGate        = nullptr;
    bool                      m_evtInFlight    = false;
    IOReturn                  m_evtStatus      = kIOReturnSuccess;
    uint32_t                  m_evtActualLen   = 0;

    IOReturn    runFirmwareUpload();
    bool        isRomMode(const RtlLocalVersion &v) const;

    IOReturn    openUSB(IOService *provider);
    bool        findHCIInterface();
    bool        findInterruptInPipe();
    void        closeUSB();

    IOReturn    hciCmd(uint16_t opcode, const void *params, uint8_t paramLen);
    IOReturn    hciEvt(uint8_t *buf, uint32_t bufCap, uint32_t *outLen);
    IOReturn    gatedEvtRead(void *, void *, void *, void *);
    static void evtCompletion(void *owner, void *parameter,
                              IOReturn status, uint32_t bytesTransferred);

    IOReturn    hciCmdSync(uint16_t opcode, const void *params, uint8_t paramLen,
                           uint8_t *evtBuf, uint32_t evtCap, uint32_t *evtLen);

    IOReturn    readLocalVersion(RtlLocalVersion *out);
    IOReturn    rtlReadRomVersion(uint8_t *outVersion);
    IOReturn    buildDownloadImage(uint8_t romVersion, uint8_t **outBuf, uint32_t *outLen);
    IOReturn    rtlDownload(const uint8_t *data, uint32_t len);
};
