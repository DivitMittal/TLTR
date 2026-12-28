"""Check the optional QMK control-only MIDI CC layer: `python3 -m unittest discover -s qmk`."""

import json
from pathlib import Path
import re
import unittest

HERE = Path(__file__).parent
KB_DIR = HERE / "piantor_tltr"
CONFIG_H = (KB_DIR / "config.h").read_text()
KEYBOARD_JSON = json.loads((KB_DIR / "keyboard.json").read_text())
KEYMAP_C = (KB_DIR / "keymaps" / "tltr" / "keymap.c").read_text()
RULES_MK = (KB_DIR / "keymaps" / "tltr" / "rules.mk").read_text()

# MIDI spec undefined / general-purpose CC ranges (avoids mod/vol/pan/sustain/all-notes-off).
ALLOWED_CC_RANGES = [(20, 31), (85, 90), (102, 119)]

EXPECTED_MIDI_LAYOUT = [
    # Upper row (left 6, right 6)
    "KC_NO",
    "MC_UNDO",
    "MC_REDO",
    "MC_MARK",
    "MC_LOOP",
    "MC_METR",
    "MC_PMRK",
    "MC_NMRK",
    "MC_TIME_L",
    "MC_TIME_R",
    "MC_SPLIT",
    "MC_DEL",
    # Home row (left 6, right 6)
    "KC_NO",
    "MC_STOP",
    "MC_PLAY",
    "MC_REC",
    "MC_SAVE",
    "MC_PUNC",
    "MC_TRKP",
    "MC_TRKN",
    "MC_FX",
    "MC_MIXR",
    "MC_TAP",
    "MC_GRID",
    # Bottom row (left 5, right 5)
    "TO(_COLEMAK)",
    "MC_MUTE",
    "MC_SOLO",
    "MC_ARM",
    "MC_MON",
    "KC_NO",
    "KC_NO",
    "KC_NO",
    "KC_NO",
    "KC_NO",
    # Thumbs (left 2, right 2)
    "MC_ZOUT",
    "MC_ZIN",
    "MC_SCRB_L",
    "MC_SCRB_R",
]


def strip_c_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    return re.sub(r"//[^\n]*", "", text)


def parse_layout_entries(source: str, layer_name: str) -> list[str]:
    cleaned = strip_c_comments(source)
    match = re.search(
        rf"\[{re.escape(layer_name)}\]\s*=\s*LAYOUT_split_2x6_1x5_2\s*\(",
        cleaned,
    )
    if not match:
        raise AssertionError(f"Could not find layer [{layer_name}] in keymap.c")
    depth = 1
    idx = match.end()
    while idx < len(cleaned) and depth > 0:
        if cleaned[idx] == "(":
            depth += 1
        elif cleaned[idx] == ")":
            depth -= 1
        idx += 1
    return [tok.strip() for tok in cleaned[match.end() : idx - 1].split(",") if tok.strip()]


def parse_layer_enum(source: str) -> list[str]:
    cleaned = strip_c_comments(source)
    match = re.search(r"enum\s+layer_names\s*\{(.*?)\}\s*;", cleaned, flags=re.DOTALL)
    if not match:
        raise AssertionError("Could not find enum layer_names in keymap.c")
    names = []
    for raw in match.group(1).splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        for item in line.split(","):
            token = item.split("=")[0].strip()
            if token:
                names.append(token)
    return names


def extract_function_body(source: str, func_name: str) -> str:
    match = re.search(rf"\b{re.escape(func_name)}\s*\([^)]*\)\s*\{{", source)
    if not match:
        raise AssertionError(f"Could not find function {func_name}")
    depth = 1
    idx = match.end()
    while idx < len(source) and depth > 0:
        if source[idx] == "{":
            depth += 1
        elif source[idx] == "}":
            depth -= 1
        idx += 1
    return source[match.end() : idx - 1]


def parse_cc_defines(source: str) -> dict[str, int]:
    cleaned = strip_c_comments(source)
    matches = re.findall(
        r"^\s*#\s*define\s+(MIDI_CC_(?!CHANNEL\b|INTERVAL\b|DEC\b|INC\b)[A-Z0-9_]+)\s+(\d+)\b",
        cleaned,
        flags=re.MULTILINE,
    )
    return {name: int(val) for name, val in matches}


class MidiCcTests(unittest.TestCase):
    def test_rules_keep_midi_opt_in(self):
        active_lines = [
            line.split("#", 1)[0].strip()
            for line in RULES_MK.splitlines()
            if line.split("#", 1)[0].strip()
        ]
        self.assertIn("MIDI_ENABLE ?= no", active_lines)
        for line in active_lines:
            self.assertNotRegex(line, r"^MIDI_ENABLE\s*=\s*yes\b")

    def test_no_piano_note_mode_bloat(self):
        cleaned = strip_c_comments(CONFIG_H) + "\n" + strip_c_comments(KEYMAP_C)
        self.assertNotRegex(cleaned, r"#\s*define\s+MIDI_BASIC\b")
        self.assertNotRegex(cleaned, r"#\s*define\s+MIDI_ADVANCED\b")
        self.assertNotRegex(cleaned, r"\bMI_[A-G]\b")

    def test_channel_16_and_unique_undefined_ccs(self):
        cleaned = strip_c_comments(KEYMAP_C)
        self.assertRegex(cleaned, r"#\s*define\s+MIDI_CC_CHANNEL\s+15\b")
        self.assertRegex(cleaned, r"#\s*define\s+MIDI_CC_DEC\s+63\b")
        self.assertRegex(cleaned, r"#\s*define\s+MIDI_CC_INC\s+65\b")
        ccs = parse_cc_defines(KEYMAP_C)
        self.assertEqual(len(ccs), 28)
        self.assertEqual(len(set(ccs.values())), len(ccs), "Duplicate CC numbers found")
        for name, cc in ccs.items():
            self.assertTrue(
                any(lo <= cc <= hi for lo, hi in ALLOWED_CC_RANGES),
                f"{name}={cc} is outside undefined/general-purpose CC ranges",
            )

    def test_layer_enum_and_guards(self):
        layers = parse_layer_enum(KEYMAP_C)
        self.assertEqual(layers[:4], ["_COLEMAK", "_TL", "_TR", "_TLTR"])
        self.assertIn("_MIDI", layers)
        if re.search(r"^\s*#define\s+LAYER_STATE_8BIT\b", CONFIG_H, flags=re.MULTILINE):
            self.assertLessEqual(len(layers), 8)
        self.assertRegex(KEYMAP_C, r"#ifdef\s+MIDI_ENABLE\s+_MIDI,\s+#endif")
        self.assertRegex(
            KEYMAP_C,
            r"#ifdef\s+MIDI_ENABLE\s+#\s*define\s+MIDI_ENTRY\s+TG\(_MIDI\)",
        )
        self.assertRegex(
            KEYMAP_C,
            r"#else\s+#\s*define\s+MIDI_ENTRY\s+KC_NO\s+#endif",
        )

    def test_tl_entry_at_physical_c_avoids_steno_slot_x(self):
        tl = parse_layout_entries(KEYMAP_C, "_TL")
        # Physical C is bottom-left row index 2 -> offset 12 (upper) + 12 (home) + 2 = 26.
        self.assertEqual(tl[26], "MIDI_ENTRY")
        self.assertEqual(tl.count("MIDI_ENTRY"), 1)
        self.assertEqual(tl[25], "KC_NO")  # physical X stays free for STENO_ENTRY
        for other in ("_COLEMAK", "_TR", "_TLTR", "_MIDI"):
            self.assertNotIn("MIDI_ENTRY", parse_layout_entries(KEYMAP_C, other))
            self.assertNotIn("TG(_MIDI)", parse_layout_entries(KEYMAP_C, other))

    def test_midi_layer_matches_38_key_cc_layout(self):
        self.assertEqual(len(KEYBOARD_JSON["layouts"]["LAYOUT_split_2x6_1x5_2"]["layout"]), 38)
        for layer in ("_COLEMAK", "_TL", "_TR", "_TLTR", "_MIDI"):
            self.assertEqual(len(parse_layout_entries(KEYMAP_C, layer)), 38, layer)
        midi = parse_layout_entries(KEYMAP_C, "_MIDI")
        self.assertEqual(midi, EXPECTED_MIDI_LAYOUT)
        self.assertNotIn("KC_TRNS", midi)

    def test_repeat_key_and_caps_word_and_suspend_safety(self):
        remember = extract_function_body(strip_c_comments(KEYMAP_C), "remember_last_key_user")
        self.assertIn("IS_QK_MIDI(keycode)", remember)
        self.assertIn("MC_UNDO", remember)
        self.assertIn("MC_SCRB_R", remember)

        caps = extract_function_body(strip_c_comments(KEYMAP_C), "caps_word_press_user")
        for forbidden in ("MC_", "IS_QK_MIDI", "MIDI_ENTRY", "TG(_MIDI)", "TO(_COLEMAK)"):
            self.assertNotIn(forbidden, caps)

        wake = extract_function_body(strip_c_comments(KEYMAP_C), "suspend_wakeup_init_user")
        self.assertIn("midi_zoom_dir = 0;", wake)
        self.assertIn("midi_scrub_dir = 0;", wake)


if __name__ == "__main__":
    unittest.main()
