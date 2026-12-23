{
  perSystem = {pkgs, ...}: {
    checks.unexpected-keyboard = pkgs.runCommand "unexpected-keyboard-tests" {nativeBuildInputs = [pkgs.python3];} ''
      python3 -B -m unittest discover -s ${../unexpected-keyboard}
      touch $out
    '';
  };
}
