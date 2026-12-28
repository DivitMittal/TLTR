# Plover HID + Lapwing Pilot Plan

This guide covers host setup, Kanata scoping, hardware acceptance checks, and
rollback for the optional `PLOVER_HID_ENABLE=yes` firmware builds on the
38-key RP2040 `piantor_tltr` (left half plugged into USB).

> Keep existing default builds (`beekeeb_piantor_tltr_tltr_{left,right}_default.uf2`)
> handy for immediate rollback. Do not bind `Enter` or command execution in
> pilot briefs.

## 1. Host Setup (Intel macOS)

1. **Install Plover** (current stable is `5.4.3` as of 2026-12-23; Intel macOS
   hang issue `opensteno/plover#1805` is closed):
   - **Declarative Nix option (`opensteno/plover-flake`)** — verified to build
     on `x86_64-darwin` (`Plover 5.4.3`, `plover-lapwing-aio 1.5.0`, and
     `hid.cpython-313-darwin.so`) when overriding `nixpkgs` to `26.05`
     (`inputs.nixpkgs.follows = "nixpkgs-x86_64-darwin"`):
     ```nix
     inputs.plover-flake = {
       url = "github:opensteno/plover-flake";
       inputs.nixpkgs.follows = "nixpkgs-x86_64-darwin";
     };
     # Package:
     inputs.plover-flake.packages.x86_64-darwin.plover.withPlugins (ps: [
       ps.plover-lapwing-aio
     ])
     ```
     Note: `plover-flake` produces a Nix-wrapped binary (`/nix/store/.../bin/plover`),
     not a signed `.app` bundle, so rebuilding changes its path and may require
     re-granting macOS Accessibility. Leave `programs.plover.settings = null`
     during the pilot so Plover can toggle output and switch systems freely.
   - **Signed `.app` fallback (stable macOS Accessibility TCC):**
     ```bash
     brew install --cask plover
     ```
     Or download `plover-5.4.3-macosx_26_0_universal2.dmg` from
     <https://github.com/opensteno/plover/releases>
     (`sha256:f8ddf07f5f48978ce6a41ba177b7ecd99136b3b391cb9831810dfe2fa5a1aaf3`).
   - Grant **Accessibility** permission (System Settings → Privacy & Security →
     Accessibility) so Plover can emit translated output.
   - Select **Configure → Machine → Plover HID** and enable output only while
     testing in a scratch editor.
2. **Stock English transport check first**:
   - Use Plover's built-in English system first to verify every physical key
     and chord in **Tools → Paper Tape** and **Tools → Layout Display**.
   - Stock English maps both `S1` (upper) and `S2` (home) to initial `S-`.
3. **Lapwing setup**:
   - Install `plover-lapwing-aio` (latest: `1.5.0`) via Plover's Plugins Manager,
     restart Plover, and choose **Configure → System → Lapwing**.
   - Re-check the active machine map after changing systems: Lapwing maps upper
     `S1` and `#1` to `#` and lower `S2` to `S-`. Firmware stays unchanged
     because all 27 `ST_*` positions report distinct Plover HID bits.
   - Check undo, spacing, capitalization, and the first word after switching
     between Colemak and `_STENO`.
4. **User briefs**:
   - Keep text-only briefs in a separate versioned user dictionary after
     checking for collisions. Never bind `Enter` or shell execution for the pilot.

## 2. Kanata Coexistence (No Double Remapping)

`kanata/tltr.kbd` has no device filter in `(defcfg ...)`, so Kanata intercepts
every keyboard device by default. While Plover HID uses a separate vendor-defined
HID interface (`Usage Page 0xFF50`, `Usage 0x4C56`, Report ID `0x50`,
non-boot protocol), Kanata will still grab the Piantor's standard keyboard
interfaces (`0x01`/`0x06`) and double-remap ordinary Colemak output.

Verified device names from `kanata --list` on this Mac:

| Hash | Vendor ID | Product ID | Product Name |
| --- | --- | --- | --- |
| `0xC6691191ED658DF4` | `48875` (`0xBEEB`) | `1` (`0x0001`) | `piantor_tltr` (×2 keyboard interfaces) |
| `0x4D63F4F8F3328F07` | `1452` (`0x05AC`) | `832` (`0x0340`) | `Apple Internal Keyboard / Trackpad` |
| `0xF74276A4DC4B950C` | `1452` (`0x05AC`) | `34304` (`0x8600`) | `TouchBarUserDevice` |

If running Kanata alongside the Piantor, add this to your local macOS Kanata
config's `(defcfg ...)` (already validated with `kanata --check`):

```lisp
macos-dev-names-exclude ("piantor_tltr")
```

Alternatively, restrict Kanata to the built-in keyboard only:

```lisp
macos-dev-names-include ("Apple Internal Keyboard / Trackpad")
```

Do not apply a global change in `kanata/tltr.kbd` without confirming Linux and
Windows device behavior.

## 3. Hardware Testing Checklist

Flash the matched pair **only with owner approval**, one half at a time
(double-tap reset / hold `BOOT`, copy the matching `.uf2` to `/Volumes/RPI-RP2/`).
Connect the **left half** to USB.

### Baseline Colemak (Plover closed and open)

- Ordinary Colemak typing works identically with Plover closed and open.
- Verify `TL`, `TR`, both `TL`→`TR` and `TR`→`TL` thumb orders, `QK_REP`,
  Caps Word, Unicode forks (`₹`, `–`, `—`), tap-dance pedal chords, pointer/zoom
  keys, scroll-reverse toggle, and one-shot/hold modifiers.

### Layer Entry, Exit, and State Safety

- Hold `TL` + tap physical `X` (`TG(_STENO)`), then release both in **both**
  orders (`X` first, then `TL`; and `TL` first, then `X`). Confirm no leaked
  `x` and `tl_pressed` clears cleanly (subsequent `TR` opens `_TR`, not `_TLTR`).
- Tap physical `Z` (`TO(_COLEMAK)`) to exit. Confirm no leaked `z`, no stuck
  modifiers, and no stuck thumbs.
- Test exiting while holding a steno key; confirm Plover receives the release
  and no bit stays stuck in Paper Tape.
- Test Caps Word on before entering `_STENO`: entering turns Caps Word off.
- Test Repeat (`QK_REP`):
  - Press a normal letter (e.g., `a`), press `TL` + `X` to enter `_STENO`,
    chord a steno stroke, press `Z` to exit, then press `QK_REP`.
  - Confirm `QK_REP` replays `a`, never a steno key or layer switch.
- Test USB unplug/replug and macOS sleep/wake (including holding a steno key
  across suspend) — confirm no stuck bits in Paper Tape.
  - Note: upstream QMK's `quantum/plover_hid.c` does not expose a clear/reset
    function for `plover_hid_report` on suspend wakeup. If a key release is
    ever missed across suspend, verify whether re-tapping that key clears it.

### Keymap & Ergonomics (Paper Tape)

Verify every physical position in raw Ireland order:

| Row | Left (L→R) | Right (L→R) |
| --- | --- | --- |
| Upper | `#1 S1 T P H *1` | `*3 F P L T D` |
| Home | `off S2 K W R *2` | `*4 R B G S Z` |
| Bottom | `exit off off off off` | `off off off off off` |
| Thumbs | `A O` | `E U` |

- Check vertical pairs (`T/K`, `P/W`, `H/R`, `F/R`, `P/B`, `L/G`, `T/S`, `D/Z`),
  both vowel pairs (`AO`, `EU`), cross-half chords, and all four star keys.
- Confirm bottom-row inert keys produce zero output in Paper Tape.
- Check for switch chatter or missed releases before altering `DEBOUNCE`. If
  bridging vertical pairs is uncomfortable on MX1A Red switches, test flat
  low-profile keycaps with tighter gaps before replacing hardware.

### Output Safety (Editor → TUI / Rex / SSH)

1. Test first in a disposable scratch text buffer.
2. Then test in an **unsent** terminal coding-agent draft locally and over
   Rex/SSH.
3. Because Plover edits prior output with `Backspace` and can hold stale context
   after ordinary typing, cursor moves, or pane switches, check specifically for:
   - deleted literals (paths, flags, identifiers),
   - stray leading/trailing spaces,
   - accidental undo across Colemak/steno boundaries,
   - accidental submission.

## 4. Keep / Iterate / Drop Evaluation

Measure **time from first input to correct unsent draft** (including corrections
and mode switches). Alternate order across three setups—Colemak alone, Colemak
with snippets, and hybrid steno—reporting median seconds, errors, and mode
switches separately for prose and mixed prompts:

- *Explain the failure in plain English and identify the smallest change that would fix it. Include the assumptions you had to make.*
- *Review the implementation for regressions. Preserve the existing interface and add a test that fails before the fix.*
- *Inspect `modules/darwin/default.nix` and explain why `nix flake check --show-trace` fails on `x86_64-darwin`.*
- *Compare `origin/master...HEAD` in `qmk/piantor_tltr/keymaps/tltr/keymap.c` and check whether `QK_REP` can replay a stroke.*

Decision rule:
- Prose improves, mixed text regresses → keep steno strictly for paragraphs.
- Repeated instructions dominate → prioritize text snippets.

## 5. Rollback

If anything misbehaves after flashing the steno pair, put each half into
bootloader mode separately (only that half connected over USB) and flash the
matched default pair:

```bash
cp beekeeb_piantor_tltr_tltr_left_default.uf2 /Volumes/RPI-RP2/   # left half
cp beekeeb_piantor_tltr_tltr_right_default.uf2 /Volumes/RPI-RP2/  # right half
```
