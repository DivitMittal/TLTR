{
  inputs,
  lib,
  customLib,
  ...
}: {
  imports = [inputs.devshell.flakeModule];

  perSystem = {
    pkgs,
    config,
    ...
  }: let
    apm = customLib.mkApmBin pkgs;
  in {
    devshells.default = {
      devshell = rec {
        name = "TLTR";
        motd = "{202}Welcome to {91}${name} {202}devshell!{reset} \n $(menu)";
        startup = {
          git-hooks.text = ''
            ${config.pre-commit.installationScript}
          '';
          apm-init.text = customLib.mkApmInit pkgs apm;
        };
        packages = lib.attrsets.attrValues {
          inherit
            (pkgs)
            ### LSPs & Formatters
            ## Nix
            nixd
            alejandra
            ## C/C++
            clang-tools
            ### QMK Toolchain
            gcc-arm-embedded-13 # arm-none-eabi-gcc for RP2040
            ;
          qmk = pkgs.writeScriptBin "qmk" ''
            exec ${pkgs.uv}/bin/uv tool run qmk "$@"
          '';
          keymap-drawer = pkgs.writeScriptBin "keymap" ''
            exec ${pkgs.uv}/bin/uv tool run --from keymap-drawer keymap "$@"
          '';
          ## AI context
          inherit apm;
        } ++ lib.optional pkgs.stdenvNoCC.hostPlatform.isDarwin config.packages.macos-key-logger;
      };
    };
  };
}
