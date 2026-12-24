{
  perSystem = {pkgs, ...}: {
    checks.qmk-keymap = pkgs.runCommand "qmk-keymap-tests" {nativeBuildInputs = [pkgs.python3];} ''
      python3 -B -m unittest discover -s ${../qmk}
      touch $out
    '';
  };
}
