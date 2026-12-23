# Unexpected Keyboard

TLTR for phones, typed with two thumbs, for
[Unexpected Keyboard](https://github.com/Julow/Unexpected-Keyboard) on Android.

| File                                         | For                                                                  |
| -------------------------------------------- | -------------------------------------------------------------------- |
| [tltr.xml](./tltr.xml)                       | Unexpected Keyboard on a phone, typed with two thumbs                |
| [b1.xml](./b1.xml)                           | Unexpected Keyboard on the Boox C69, with an explicit portrait split |
| [termux-launcher.xml](./termux-launcher.xml) | Termux Launcher's built-in keyboard: `~/.termux/keyboard/layout.xml` |

- Letters are QWERTY. Numbers and symbols are corner swipes, with 789 on U I O, 456 on J K L,
  123 on M , . and 0 on N.
- Fn is the navigation layer (arrows on I J K L). Fn with a number swipe gives F1 to F10.
- Shift and Backspace sit at the ends of the bottom letter row, around one central Space.
- Editing swipes: A select all, Z undo, Y redo, X cut, C copy, V paste, G jump a word,
  Backspace delete a word.

The Termux Launcher file is the phone layout plus launcher actions. `b1.xml` keeps the same letters and symbols but splits the rows for the C69. Change the shared positions together.
Nix users can read the files from the flake input, e.g.
`inputs.TLTR + "/unexpected-keyboard/tltr.xml"`.

Run the tests with `python3 -m unittest discover -s unexpected-keyboard`.
