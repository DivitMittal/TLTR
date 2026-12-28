# QMK Firmware for TLTR Layout

This directory contains the QMK firmware implementation of the TLTR keyboard layout for the Piantor keyboard.

## Overview

The QMK implementation provides hardware-level key remapping and advanced features that work independently of the operating system. This is ideal for users who want their layout to work consistently across different machines or operating systems without installing software.

## Target Keyboard

- **Keyboard**: Modified [Piantor](https://github.com/beekeeb/piantor) by beekeeb
- **Microcontroller**: RP2040 (Raspberry Pi Pico)
- **Layout**: 38-key split keyboard
- **Firmware directory**: `piantor_tltr/`

## Directory Structure

```
qmk/
└── piantor_tltr/          # Custom keyboard variant for TLTR
    ├── config.h           # Keyboard configuration
    ├── keyboard.json      # Keyboard metadata and layout
    ├── README.md          # Keyboard-specific documentation
    └── keymaps/
        └── tltr/
            └── keymap.c   # TLTR keymap implementation
```

## Building the Firmware

### Prerequisites

1. QMK CLI installed and set up:

   ```bash
   uv tool install qmk
   qmk setup
   ```

2. Symlink the custom keyboard to QMK firmware:
   ```bash
   ln -s /path/to/TLTR/qmk/piantor_tltr keyboards/beekeeb/piantor_tltr
   ```

### Compilation

Each half gets its own build. The left half is hardcoded as master, so it is
the one that must be plugged into USB.

```bash
qmk compile -kb beekeeb/piantor_tltr -km tltr -e TLTR_HALF=left  -e TARGET=beekeeb_piantor_tltr_tltr_left
qmk compile -kb beekeeb/piantor_tltr -km tltr -e TLTR_HALF=right -e TARGET=beekeeb_piantor_tltr_tltr_right
```

Or using make (from the `qmk_firmware` directory):

```bash
make beekeeb/piantor_tltr:tltr TLTR_HALF=left  TARGET=beekeeb_piantor_tltr_tltr_left
make beekeeb/piantor_tltr:tltr TLTR_HALF=right TARGET=beekeeb_piantor_tltr_tltr_right
```

The compiled firmware will be at:

```
.build/beekeeb_piantor_tltr_tltr_left.uf2
.build/beekeeb_piantor_tltr_tltr_right.uf2
```

### Flashing

Flash each half separately, with only that half connected over USB:

1. Put the half into bootloader mode:
   - Hold the BOOT button while plugging in the USB cable

2. The half will appear as a USB mass storage device

3. Copy the matching `.uf2` file to the mounted drive:

   ```bash
   cp .build/beekeeb_piantor_tltr_tltr_left.uf2 /Volumes/RPI-RP2/   # left half
   cp .build/beekeeb_piantor_tltr_tltr_right.uf2 /Volumes/RPI-RP2/  # right half
   ```

4. The half will automatically reboot with the new firmware

## Optional Plover HID layer

Use upstream QMK with the August 2026 steno keycode changes or newer.
Add `-e PLOVER_HID_ENABLE=yes` to both compile commands above, using
distinct target names for the steno builds. Keep serial steno disabled.
The default builds retain the ordinary TLTR keymap.

Hold TL and tap the Colemak X position, then release both before writing.
Tap the Colemak Z position to exit after releasing the stroke. All other
bottom-row keys are inert in this mode. The left half connects to USB.

| Position | Left, left to right | Right, left to right |
| --- | --- | --- |
| Upper | `#1 S1 T P H *1` | `*3 F P L T D` |
| Home | `off S2 K W R *2` | `*4 R B G S Z` |
| Thumbs | `A O` | `E U` |

Choose Plover HID as the machine in Plover 5.1+ and enable output.
For Lapwing, install plover-lapwing-aio, restart, then select Lapwing
under Configure → System. Check the machine map and Paper Tape. Lapwing
uses upper S1 for # and lower S2 for S-. Stock English uses both for S-.
Keep the distinct physical reports so either theory works. On macOS grant
Plover Accessibility and keep host keyboard remapping off the Piantor.
See [PLOVER-PILOT.md](PLOVER-PILOT.md) for host setup, Kanata scoping,
hardware acceptance checks, and rollback steps.
