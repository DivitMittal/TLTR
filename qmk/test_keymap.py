"""Check the QMK TLTR keymap and optional Plover HID layer: `python3 -m unittest discover -s qmk`."""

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

# Expected raw Ireland-order positions for the optional 38-key _STENO layer.
EXPECTED_STENO_LAYOUT = [
    # Upper row (left 6, right 6)
    "ST_N1",
    "ST_S1",
    "ST_TL",
    "ST_PL",
    "ST_HL",
    "ST_ST1",
    "ST_ST3",
    "ST_FR",
    "ST_PR",
    "ST_LR",
    "ST_TR",
    "ST_DR",
    # Home row (left 6, right 6)
    "KC_NO",
    "ST_S2",
    "ST_KL",
    "ST_WL",
    "ST_RL",
    "ST_ST2",
    "ST_ST4",
    "ST_RR",
    "ST_BR",
    "ST_GR",
    "ST_SR",
    "ST_ZR",
    # Bottom row (left 5, right 5)
    "TO(_COLEMAK)",
    "KC_NO",
    "KC_NO",
    "KC_NO",
    "KC_NO",
    "KC_NO",
    "KC_NO",
    "KC_NO",
    "KC_NO",
    "KC_NO",
    # Thumbs (left 2, right 2)
    "ST_A",
    "ST_O",
    "ST_E",
    "ST_U",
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
    inner = cleaned[match.end() : idx - 1]
    return [tok.strip() for tok in inner.split(",") if tok.strip()]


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


class QmkKeymapTests(unittest.TestCase):
    def test_rules_keep_plover_hid_opt_in_and_serial_steno_off(self):
        active_lines = [
            line.split("#", 1)[0].strip()
            for line in RULES_MK.splitlines()
            if line.split("#", 1)[0].strip()
        ]
        self.assertIn("PLOVER_HID_ENABLE ?= no", active_lines)
        for line in active_lines:
            self.assertNotRegex(line, r"^STENO_ENABLE\s*[:?]?=\s*yes\b")
            self.assertNotRegex(line, r"^PLOVER_HID_ENABLE\s*=\s*yes\b")

    def test_layer_state_bit_width_fits_all_layers(self):
        layers = parse_layer_enum(KEYMAP_C)
        self.assertEqual(layers[:4], ["_COLEMAK", "_TL", "_TR", "_TLTR"])
        self.assertIn("_STENO", layers)
        if re.search(r"^\s*#define\s+LAYER_STATE_8BIT\b", CONFIG_H, flags=re.MULTILINE):
            self.assertLessEqual(len(layers), 8)

    def test_steno_enum_and_layer_are_guarded_by_plover_hid_enable(self):
        self.assertRegex(
            KEYMAP_C,
            r"#ifdef\s+PLOVER_HID_ENABLE\s+_STENO,\s+#endif",
        )
        self.assertRegex(
            KEYMAP_C,
            r"#ifdef\s+PLOVER_HID_ENABLE\s+#\s*define\s+STENO_ENTRY\s+TG\(_STENO\)\s+#else\s+#\s*define\s+STENO_ENTRY\s+KC_NO\s+#endif",
        )
        self.assertRegex(
            KEYMAP_C,
            r"#ifdef\s+PLOVER_HID_ENABLE\s*(?://[^\n]*\n\s*)*\[_STENO\]\s*=",
        )

    def test_all_layers_match_38_key_matrix_layout(self):
        layout_keys = KEYBOARD_JSON["layouts"]["LAYOUT_split_2x6_1x5_2"]["layout"]
        self.assertEqual(len(layout_keys), 38)
        for layer in ("_COLEMAK", "_TL", "_TR", "_TLTR", "_STENO"):
            entries = parse_layout_entries(KEYMAP_C, layer)
            self.assertEqual(len(entries), 38, f"Layer {layer} has {len(entries)} keys")

    def test_tl_entry_is_only_at_physical_x(self):
        tl = parse_layout_entries(KEYMAP_C, "_TL")
        # Physical X is bottom-left row index 1 -> offset 12 (upper) + 12 (home) + 1 = 25.
        self.assertEqual(tl[25], "STENO_ENTRY")
        self.assertEqual(tl.count("STENO_ENTRY"), 1)
        for other in ("_COLEMAK", "_TR", "_TLTR", "_STENO"):
            self.assertNotIn("STENO_ENTRY", parse_layout_entries(KEYMAP_C, other))
            self.assertNotIn("TG(_STENO)", parse_layout_entries(KEYMAP_C, other))

    def test_steno_layer_matches_ireland_order_and_keeps_bottom_row_inert(self):
        steno = parse_layout_entries(KEYMAP_C, "_STENO")
        self.assertEqual(steno, EXPECTED_STENO_LAYOUT)
        self.assertNotIn("KC_TRNS", steno)
        # All 27 distinct physical steno keys remain separate (no merged S3/combined keys).
        steno_codes = [k for k in steno if k.startswith("ST_")]
        self.assertEqual(len(steno_codes), 27)
        self.assertEqual(len(set(steno_codes)), 27)
        # Only bottom-row exit key (physical Z, index 24) is active.
        bottom_row = steno[24:34]
        self.assertEqual(bottom_row, ["TO(_COLEMAK)"] + ["KC_NO"] * 9)

    def test_repeat_key_excludes_steno_keycodes(self):
        body = extract_function_body(strip_c_comments(KEYMAP_C), "remember_last_key_user")
        self.assertRegex(
            body,
            r"#ifdef\s+PLOVER_HID_ENABLE\s+if\s*\(\s*IS_QK_STENO\s*\(\s*keycode\s*\)\s*\)\s*\{\s*return\s+false;\s*\}\s+#endif",
        )

    def test_caps_word_does_not_whitelist_steno_or_layer_switch_keys(self):
        body = extract_function_body(strip_c_comments(KEYMAP_C), "caps_word_press_user")
        for forbidden in ("ST_", "IS_QK_STENO", "STENO_ENTRY", "TG(_STENO)", "TO(_COLEMAK)"):
            self.assertNotIn(forbidden, body)


if __name__ == "__main__":
    unittest.main()
