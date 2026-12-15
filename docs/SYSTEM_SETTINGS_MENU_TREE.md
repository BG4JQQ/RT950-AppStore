# Setup

Canonical firmware setup tree (`MENU_TOP` / Dock `cfg_info`). Generated from `src/ui/menu_defs.c` on 2026-12-15.

**Basic Skin** top-level rows only (full tree is below): promotes **Main Mode**, inserts **Skin & Layout** before **Display & Sound**; opening a row uses the same subtree as in this document.

```
 1. Main Mode (shortcut → Channel / VFO)
 2. Channel / VFO
 3. Zone & Scan
 4. Radio
 5. CW & Digital
 6. APRS
 7. Location, Time & Alerts
 8. Skin & Layout (basicskin app)
 9. Display & Sound
10. Keys
11. App Settings
12. Power & System
```

```
Setup
├─ Channel / VFO
│  ├─ VFO mode
│  │  ├─ Main Mode
│  │  ├─ Trans Power
│  │  ├─ Bandwidth
│  │  ├─ Step
│  │  ├─ Direction
│  │  ├─ Offset
│  │  ├─ Busy Lockout
│  │  ├─ Scramble
│  │  ├─ Tones
│  │  │  ├─ RX CTCSS
│  │  │  ├─ RX DCS
│  │  │  ├─ TX CTCSS
│  │  │  ├─ TX DCS
│  │  │  ├─ Encryption
│  │  │  └─ FHSS CODE
│  │  ├─ CH-Memory
│  │  └─ CH-Delete
│  └─ Channel mode
│     ├─ Main Mode
│     ├─ Trans Power
│     ├─ Bandwidth
│     ├─ Busy Lockout
│     ├─ Scramble
│     ├─ Tones
│     │  ├─ RX CTCSS
│     │  ├─ RX DCS
│     │  ├─ TX CTCSS
│     │  ├─ TX DCS
│     │  ├─ Encryption
│     │  └─ FHSS CODE
│     ├─ CH-Edit Name
│     ├─ Scan Add
│     ├─ CH-Memory
│     └─ CH-Delete
├─ Zone & Scan
│  ├─ VFO mode
│  │  ├─ Zone Select
│  │  ├─ Zone Or Channel
│  │  ├─ Scan Mode
│  │  ├─ VFO Scan Range
│  │  ├─ Scan Memory
│  │  └─ Scan SubCode
│  │     ├─ CTCSS
│  │     └─ DCS
│  └─ Channel mode
│     ├─ Zone Select
│     ├─ Zone Or Channel
│     ├─ Scan Mode
│     ├─ Scan Memory
│     └─ Scan SubCode
│        ├─ CTCSS
│        └─ DCS
├─ Radio
│  ├─ SQL
│  ├─ Dual Watch
│  ├─ VFO Count
│  ├─ SSB/CW Filter
│  ├─ AM Improve
│  ├─ Fake Mode
│  ├─ DSB TX Shift
│  ├─ Mic Gain
│  ├─ TX Delay
│  ├─ TOT
│  ├─ Single Ptt Mode
│  ├─ Radio Interrupt
│  ├─ ROGER
│  ├─ TAIL
│  ├─ SOS Mode
│  ├─ VOX
│  │  ├─ VOX Switch
│  │  ├─ VOX Level
│  │  └─ VOX Delay
│  ├─ Repeater
│  │  ├─ Repeater Mode
│  │  ├─ Cross Band Repeat
│  │  ├─ R-TONE
│  │  ├─ RP-STE
│  │  ├─ RPT-RL
│  │  └─ RPT-Speaker
│  ├─ Signaling
│  │  ├─ S-CODE
│  │  ├─ PTT-ID
│  │  ├─ DTMF PTT Delay
│  │  ├─ DTMF On Time
│  │  ├─ DTMF Off Time
│  │  └─ DTMFST
│  └─ Auto CQ
│     ├─ Auto CQ
│     ├─ Auto CQ Times
│     ├─ Auto CQ Wait
│     └─ Auto CQ Stop
├─ CW & Digital
│  ├─ CW
│  │  ├─ CW Tone
│  │  ├─ CW Speed
│  │  ├─ Morse Key Type
│  │  ├─ Iambic Mode
│  │  ├─ CW Delay
│  │  ├─ Paddle
│  │  ├─ Key Debounce
│  │  ├─ CW Output
│  │  └─ TX Ready
│  ├─ FT8 TX Method
│  ├─ FT8 DC Dev
│  ├─ QSO Log
│  │  ├─ Auto Log
│  │  ├─ Max Records
│  │  └─ Logged
│  ├─ SSTV Detect
│  ├─ DV Detect
│  └─ D-STAR Decoder
├─ APRS
│  ├─ APRS ON/OFF
│  ├─ Beacon List
│  ├─ Sms
│  │  ├─ Contact
│  │  ├─ Add Contact
│  │  ├─ Message
│  │  ├─ Quick Message
│  │  ├─ Clear Quick Message
│  │  ├─ Message Ack
│  │  └─ Clear Message
│  ├─ Beacon Setup
│  │  ├─ Callsign
│  │  ├─ SSID
│  │  ├─ Path Choose
│  │  ├─ User Path
│  │  │  ├─ Digi1 Path
│  │  │  ├─ Digi1 SSID
│  │  │  ├─ Digi2 Path
│  │  │  └─ Digi2 SSID
│  │  ├─ Source Position
│  │  ├─ Stations Symbol
│  │  ├─ Custom Icons
│  │  ├─ MIC-E Type
│  │  └─ Message
│  ├─ Beacon Type
│  │  ├─ Beacon Type
│  │  └─ Timing Time
│  ├─ Repeater Setting
│  │  ├─ DIGI CH
│  │  ├─ Routing
│  │  └─ DIGI Tx Wait
│  └─ Advanced
│     ├─ APRS CH
│     ├─ APRS Tx Delay
│     ├─ APRS Mute
│     ├─ APRS Ringer
│     ├─ RX Popup
│     ├─ RX Beacon Clear
│     ├─ RX Popup Time
│     ├─ TNC Type
│     ├─ Reporting APP
│     └─ Factory Setting
├─ Location, Time & Alerts
│  ├─ GPS
│  ├─ Time Zone
│  ├─ Half Hour Time Zone
│  ├─ Position
│  ├─ Distance Unit
│  ├─ Altitude Unit
│  ├─ Speed Unit
│  ├─ My Position
│  │  ├─ Set Latitude
│  │  ├─ Latitude NS Set
│  │  ├─ Set Longitude
│  │  ├─ Longitude WE Set
│  │  └─ Fixed altitude
│  ├─ Test GPS Mode
│  ├─ Before AOS
│  ├─ Repeater Near
│  ├─ Station Near
│  ├─ Places Near
│  ├─ Alarm Hour
│  ├─ Alarm Min
│  ├─ Timer
│  └─ NOAA Alert
├─ Display & Sound
│  ├─ Theme
│  ├─ Back Light
│  ├─ Breath Led
│  ├─ Power On Display
│  ├─ SWPC Scroll
│  ├─ MDF-A
│  ├─ MDF-B
│  ├─ MDF-C
│  ├─ Menu OutTime
│  ├─ Beep Prompt
│  ├─ Voice
│  └─ Language
├─ Keys
│  ├─ Keypad Lock
│  ├─ PF1
│  ├─ PF1 Long
│  ├─ PF2
│  ├─ PF2 Long
│  ├─ LEFT Long
│  ├─ RIGHT Long
│  ├─ [0] Long
│  ├─ [1] Long
│  ├─ [2] Long
│  ├─ [3] Long
│  ├─ [4] Long
│  ├─ [5] Long
│  ├─ [6] Long
│  ├─ [7] Long
│  ├─ [8] Long
│  ├─ [9] Long
│  └─ Key Defaults
│     ├─ PF1 Default
│     ├─ PF2 Default
│     ├─ PF2 Long Default
│     ├─ [0] Default
│     ├─ [1] Default
│     ├─ [2] Default
│     ├─ [3] Default
│     ├─ [4] Default
│     ├─ [5] Default
│     ├─ [6] Default
│     ├─ [7] Default
│     ├─ [8] Default
│     └─ [9] Default
├─ App Settings
└─ Power & System
   ├─ Power
   │  ├─ TX Meter
   │  ├─ SWR Warning
   │  ├─ Sleep Mode
   │  ├─ Battery mAh
   │  ├─ Wake Morse
   │  └─ Batt Info
   ├─ Battery Save
   ├─ Power Dly Time
   ├─ CPU Clock
   ├─ Bluetooth
   ├─ Reset
   │  ├─ VFO Mode
   │  │  └─ Sure to Reset?
   │  └─ Reset All
   │     └─ Sure to Reset?
   └─ About
```
