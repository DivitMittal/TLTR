"""Check the Unexpected Keyboard layouts: `python3 -m unittest discover -s unexpected-keyboard`."""

from pathlib import Path
import string
import unittest
import xml.etree.ElementTree as ET

HERE = Path(__file__).parent
LAYOUT = (HERE / "tltr.xml").read_text()
LAUNCHER = (HERE / "termux-launcher.xml").read_text()
SPLIT = (HERE / "b1.xml").read_text()
DIRECTIONS = ("c", "n", "ne", "e", "se", "s", "sw", "w", "nw")


class LayoutTests(unittest.TestCase):
    def setUp(self):
        self.rows = ET.fromstring(LAYOUT).findall("row")
        self.keys = [key for row in self.rows for key in row]

    def test_rows_fill_the_width(self):
        for row in self.rows:
            self.assertAlmostEqual(sum(float(k.get("width", 1)) + float(k.get("shift", 0)) for k in row), 10, places=2)

    def test_every_ascii_character_is_reachable(self):
        values = {k.get(d) for k in self.keys for d in DIRECTIONS} - {None}
        values |= {m.get("b") for m in ET.fromstring(LAYOUT).iter("shift") if m.get("a") in values}
        values = {v[1:] if len(v) == 2 and v[0] == "\\" else v for v in values}
        missing = {chr(c) for c in range(33, 127)} - values - set(string.ascii_uppercase)
        self.assertEqual(missing, set())

    def test_numbers_and_symbols_keep_tltr_positions(self):
        swipes = {k.get("c"): k.get("ne") for k in self.keys}
        expected = dict(zip("uiojklnm,.", "7894560123")) | dict(zip("qwerasdfcvyhp;", "!@#$&[{(<>%*+-"))
        self.assertEqual({k: swipes[k].lstrip("\\") for k in expected}, expected)

    def test_editing_swipes_follow_ctrl_shortcuts(self):
        keys = {k.get("c"): k for k in self.keys}
        self.assertEqual(keys["a"].get("se"), "selectAll")
        for letter, action in {"z": "undo", "y": "redo", "x": "cut", "c": "copy", "v": "paste"}.items():
            self.assertEqual(keys[letter].get("sw"), action)

    def test_letters_are_single_taps(self):
        taps = [k.get("c") for k in self.keys]
        for letter in string.ascii_lowercase:
            self.assertEqual(taps.count(letter), 1, letter)

    def test_launcher_only_adds_its_own_swipes(self):
        root = ET.fromstring(LAUNCHER)
        for key in root.iter("key"):
            for name, value in list(key.attrib.items()):
                if value.startswith("tool:") or value == "switch_backward":
                    del key.attrib[name]
        dump = lambda r: [(e.tag, e.attrib) for e in r.iter()]
        self.assertEqual(dump(root), dump(ET.fromstring(LAYOUT)))


if __name__ == "__main__":
    unittest.main()

class SplitLayoutTests(LayoutTests):
    def setUp(self):
        self.rows = ET.fromstring(SPLIT).findall("row")
        self.keys = [key for row in self.rows for key in row]

    def test_rows_fill_the_width(self):
        for row in self.rows[:-1]:
            self.assertAlmostEqual(sum(float(k.get("width", 1)) + float(k.get("shift", 0)) for k in row), 10, places=2)
        bottom = self.rows[-1]
        self.assertAlmostEqual(sum(float(k.get("width", 1)) + float(k.get("shift", 0)) for k in bottom), 10, places=2)

    def test_gap_is_before_the_right_hand(self):
        expected = {"q": "y", "a": "h", "z": "n"}
        for row in self.rows[:3]:
            self.assertEqual([k.get("c") for k in row if k.get("split_before")], [expected[row[0].get("c")]])

    def test_launcher_only_adds_its_own_swipes(self):
        self.skipTest("launcher matches the two-thumb layout, not the split")

    def test_editing_swipes_follow_ctrl_shortcuts(self):
        self.skipTest("editing swipes belong to the two-thumb layout")
