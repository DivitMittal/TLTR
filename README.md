<h1 align='center'>TLTR</h1>
<div align='center'>
    <img title='TLTR' src='./assets/logo.png' alt='Logo for the layout' height='250' width='250'/>
</div>

---

<div align='center'>
    <a href="https://github.com/DivitMittal/TLTR/actions/workflows/flake-check.yml">
        <img src="https://github.com/DivitMittal/TLTR/actions/workflows/flake-check.yml/badge.svg" alt="nix-flake-check"/>
    </a>
    <a href="https://github.com/DivitMittal/TLTR/actions/workflows/keymap-drawer.yml">
        <img src="https://github.com/DivitMittal/TLTR/actions/workflows/keymap-drawer.yml/badge.svg" alt="gen-keymap-drawing"/>
    </a>
    <a href="https://github.com/DivitMittal/TLTR/actions/workflows/flake-lock-update.yml">
        <img src="https://github.com/DivitMittal/TLTR/actions/workflows/flake-lock-update.yml/badge.svg" alt="update-flake-lock"/>
    </a>
    <a href="https://github.com/DivitMittal/TLTR/actions/workflows/kanata-check.yml">
        <img src="https://github.com/DivitMittal/TLTR/actions/workflows/kanata-check.yml/badge.svg" alt="kanata-check"/>
    </a>
    <a href="https://github.com/DivitMittal/TLTR/actions/workflows/qmk-build.yml">
        <img src="https://github.com/DivitMittal/TLTR/actions/workflows/qmk-build.yml/badge.svg" alt="qmk-build"/>
    </a>
</div>

---

A 38-key, four-layer input specification implemented as host-side remapping,
keyboard firmware, foot-pedal HID devices and a touch layout.

| Layer | Domain |
| --- | --- |
| Base | [Colemak Mod-DH](https://github.com/ColemakMods/mod-dh), wide and angle variant on ANSI |
| TL | Navigation and modifiers |
| TR | Numerals and symbols |
| TLTR | Pointer, media and display |

It optimises for low pointer dependency, symbol access without reaches,
shortcuts without contortion, and parity between
[ANSI](https://commons.wikimedia.org/wiki/File:ANSI_Keyboard_Layout_Diagram_with_Form_Factor.svg)
and column-staggered splits such as [Corne](https://github.com/foostan/crkbd/),
[Cantor](https://github.com/diepala/cantor) and
[Ferris](https://github.com/pierrechevalier83/ferris).

<div align='center'>
    <table>
        <tr>
            <th>Split</th>
            <th>ANSI</th>
        </tr>
        <tr>
            <td>
                <img title='TLTR Split Keyboard' src='./assets/tltr.svg' alt='Split keyboard layout visualization'/>
            </td>
            <td>
                <img title='TLTR ANSI Keyboard' src='./assets/tltr-ansi.svg' alt='ANSI keyboard layout visualization'/>
            </td>
        </tr>
    </table>
</div>

## Implementations

| Target | Substrate | Notes |
| --- | --- | --- |
| Any keyboard | [Kanata](https://github.com/jtroo/kanata/) on macOS, Windows and Linux | [Karabiner DriverKit](https://github.com/pqrs-org/Karabiner-DriverKit-VirtualHIDDevice), [Interception](https://github.com/oblitum/Interception) or evdev, with per-platform action blocks. The display-off key needs X11 on Linux |
| Split keyboard | [QMK](https://qmk.fm/) on an [RP2040](https://www.raspberrypi.com/products/rp2040/) [Piantor](https://github.com/beekeeb/piantor) | Fixed per-half roles, full-duplex inter-half serial, asymmetric debounce, OS-aware Unicode, key overrides, caps word |
| Foot pedals | RP2040 native USB HID, or serial on an Arduino Uno | Two pedals, hold and double-tap-hold gestures |
| Touch | [Unexpected Keyboard](https://github.com/Julow/Unexpected-Keyboard) and [Termux Launcher](https://github.com/PickleHik3/termux-launcher) | Two-thumb QWERTY adaptation with swipe symbols, and an e-ink variant |

- **Compound layer state.** TLTR is reachable from either thumb in any order and has to unwind without stranding a layer. Kanata and QMK each solve this with their own primitives.
- **Semantic parity over keycode parity.** The implementations share positions and intent, while modifiers, media and display actions resolve per platform.

![Split keyboard with Cherry MX1A switches](./assets/split_keyboard.png)

<p align="center">
    <img title="Dual Foot Pedal Keymap" src="./assets/pedals.svg" alt="Dual foot pedal keymap visualization"/>
</p>

## Delivery and assurance

- **Nix.** A [Home Manager](https://github.com/nix-community/home-manager) module runs the host layout under [kanata-tray](https://github.com/rszyma/kanata-tray), including DriverKit daemon control on macOS.
- **CI.** Kanata parses the configuration, QMK firmware compiles, the touch layouts are unit-tested, and the diagrams are redrawn from their own source.

## References

- [TLTR-userspace](https://github.com/DivitMittal/TLTR-userspace): companion window management, `F16`/`F17`/`Hyper` pseudo-modifiers and pointer modes for macOS (Hammerspoon + yabai), Linux (Sway) and Windows (AutoHotkey v2 + Komorebi)
- [QMK firmware](./qmk/README.md), [pedals](./pedals/README.md) and [touch layouts](./unexpected-keyboard/README.md)
- Inspired by [Seniply](https://github.com/stevep99/seniply)
- Source-available under [HONCL-1.0](./LICENSE)
