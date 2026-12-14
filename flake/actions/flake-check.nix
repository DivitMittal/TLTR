{
  common-on,
  common-permissions,
  common-actions,
  inputs,
  ...
}: {
  flake.actions-nix.workflows.".github/workflows/flake-check.yml" = {
    on = common-on;
    jobs.checking-flake = {
      permissions = common-permissions;
      steps =
        common-actions
        ++ [
          {
            uses = "DeterminateSystems/nix-installer-action@3138316df39ed29be04236d7ffc686fa525866aa"; # v23
          }
          {
            name = "Magic Nix Cache(Use GitHub Actions Cache)";
            uses = "DeterminateSystems/magic-nix-cache-action@84c0677f58dcedf3b91f8223ce36a9ea5b3c84b7"; # v15
            "with".use-flakehub = false;
          }
          {
            name = "Run nix flake check";
            run = "nix flake check --impure --all-systems --no-build";
          }
        ];
    };
  };
}
