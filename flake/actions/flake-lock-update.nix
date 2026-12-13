{
  lib,
  common-permissions,
  common-actions,
  inputs,
  ...
}: let
  # Cron ORs day-of-month and day-of-week when both are set, so "first Sunday"
  # can't be expressed directly: fire on days 1-7 and let this gate pick Sunday.
  gate = {
    name = "Gate to first Sunday of the month";
    id = "gate";
    run = ''
      if [ "$GITHUB_EVENT_NAME" != schedule ] || [ "$(date -u +%u)" = 7 ]; then
        echo "run=true" >> "$GITHUB_OUTPUT"
      else
        echo "run=false" >> "$GITHUB_OUTPUT"
      fi
    '';
  };
  gated = step: step // {"if" = "steps.gate.outputs.run == 'true'";};
in {
  flake.actions-nix.workflows.".github/workflows/flake-lock-update.yml" = {
    on = {
      workflow_dispatch = {};
      schedule = [
        {
          cron = "0 0 1-7 * *"; # Days 1-7; the gate step keeps only Sunday
        }
      ];
    };
    jobs.locking-flake = {
      permissions =
        common-permissions
        // {
          issues = "write";
          pull-requests = "write";
        };
      steps =
        [gate]
        ++ lib.map gated (common-actions
          ++ [
            {
              uses = "DeterminateSystems/nix-installer-action@3138316df39ed29be04236d7ffc686fa525866aa"; # v23
            }
            {
              name = "Update flake.lock";
              uses = "DeterminateSystems/update-flake-lock@da03c0f078bc4b2c37ee4f7e072d34bf8f188bb3"; # v29
            }
          ]);
    };
  };
}
