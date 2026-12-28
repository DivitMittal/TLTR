# MIDI CC Control Layer

Opt-in USB-MIDI **control-only** layer (`MIDI_ENABLE=yes`) designed to
complement a separate MIDI keyboard or synth controller. It sends **Control
Change (CC) messages only** on **MIDI Channel 16** (0-indexed `15`) using
MIDI's undefined/general-purpose CC ranges—no piano note keycodes, no
collision with channel 1 note/velocity/mod-wheel/sustain input, and zero
changes to default builds.

## Build

Add `-e MIDI_ENABLE=yes` on both halves (with distinct target names):

```bash
qmk compile -c -kb beekeeb/piantor_tltr -km tltr \
  -e TLTR_HALF=left -e MIDI_ENABLE=yes \
  -e TARGET=beekeeb_piantor_tltr_tltr_left_midi

qmk compile -c -kb beekeeb/piantor_tltr -km tltr \
  -e TLTR_HALF=right -e MIDI_ENABLE=yes \
  -e TARGET=beekeeb_piantor_tltr_tltr_right_midi
```

Compatible with `PLOVER_HID_ENABLE=yes` (5 USB endpoints total on RP2040).
Default builds leave `MIDI_ENABLE` off (`MIDI_ENABLE ?= no`).

## Entry & Exit

- **Enter**: hold `TL` and tap physical `C` (`TG(_MIDI)`), then release both.
  (Physical `X` stays free for the optional Plover HID `_STENO` entry.)
- **Exit**: tap physical `Z` (`TO(_COLEMAK)`).
- Caps Word is cancelled on entry. Repeat Key (`QK_REP`) ignores all `MC_*`
  and `IS_QK_MIDI` keycodes so it never replays transport/record/delete actions.

## MIDI Channel 16 CC Map

Button CCs send `127` on press and `0` on release. Thumb keys send relative
**offset binary** values (`63` = `-1`, `65` = `+1`) immediately on press and
repeat every `40 ms` while held.

### Left Hand

| Row | Key 1 | Key 2 | Key 3 | Key 4 | Key 5 | Key 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Upper | `off` | Undo (`CC 20`) | Redo (`CC 21`) | Marker (`CC 22`) | Loop (`CC 23`) | Metronome (`CC 24`) |
| Home | `off` | Stop (`CC 25`) | Play (`CC 26`) | Record (`CC 27`) | Save (`CC 28`) | Punch/Pre-roll (`CC 29`) |
| Bottom | — | Exit (`TO(_COLEMAK)`) | Mute (`CC 30`) | Solo (`CC 31`) | Arm (`CC 85`) | Monitor (`CC 86`) |
| Thumbs | — | — | — | Zoom Out (`CC 110: 63`) | Zoom In (`CC 110: 65`) | — |

### Right Hand

| Row | Key 1 | Key 2 | Key 3 | Key 4 | Key 5 | Key 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Upper | Prev Marker (`CC 87`) | Next Marker (`CC 88`) | Sel Start (`CC 89`) | Sel End (`CC 90`) | Split (`CC 102`) | Delete (`CC 103`) |
| Home | Prev Track (`CC 104`) | Next Track (`CC 105`) | FX Toggle (`CC 106`) | Mixer (`CC 107`) | Tap Tempo (`CC 108`) | Snap/Grid (`CC 109`) |
| Bottom | `off` | `off` | `off` | `off` | `off` | — |
| Thumbs | — | Scrub Left (`CC 111: 63`) | Scrub Right (`CC 111: 65`) | — | — | — |

## Host MIDI Setup

1. Enable **`piantor_tltr`** in your host audio/MIDI app for **Control / Remote
   messages only** (keep regular MIDI note input disabled so control presses
   cannot be recorded as note events).
2. Leave your dedicated MIDI keyboard enabled for normal note input on
   channel 1 as usual.
3. Map button CCs as momentary triggers/toggles and map `CC 110` (Zoom) /
   `CC 111` (Scrub/Jog) using **Relative offset binary (`63` = `-1`, `65` = `+1`)**.

## Testing & Rollback

1. Test ordinary Colemak and TLTR layers with MIDI apps closed first.
2. With your MIDI keyboard and host app connected, verify:
   - Notes from your MIDI keyboard record cleanly.
   - Pressing keys on `_MIDI` sends only channel 16 CCs and never records note
     events into an armed track.
   - Holding thumb keys smoothly repeats relative CCs and stops immediately on
     release (including across exit or macOS sleep/wake).
   - `QK_REP` after exiting `_MIDI` replays the previous Colemak letter, not
     any MIDI control key.
3. **Rollback**: flash the matched default `.uf2` pair separately on each half.
