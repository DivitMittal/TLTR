{
  perSystem = {pkgs, ...}: {
    checks.qmk-midi-cc = pkgs.runCommand "qmk-midi-cc-tests" {nativeBuildInputs = [pkgs.python3];} ''
      python3 -B -m unittest discover -s ${../qmk} -p 'test_midi_cc.py'
      touch $out
    '';
  };
}
