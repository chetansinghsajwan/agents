{
    description = "Agent skills and the evals that test them";

    inputs = {
        nixpkgs.url = "github:nixos/nixpkgs/nixos-unstable";

        # semgrep-core fails to build on the current unstable (a patchelf assertion), so semgrep comes
        # from the same older revision as the dotfiles. Drop it when unstable builds semgrep again.
        nixpkgs-semgrep.url = "github:nixos/nixpkgs/d5cc6833999746cffdfe0598f7bc801a57b887a9";
    };

    outputs = {
        nixpkgs,
        nixpkgs-semgrep,
        ...
    }: let
        # The systems the pinned pkl release binary exists for.
        systems = ["x86_64-linux" "aarch64-darwin"];
        forEachSystem = nixpkgs.lib.genAttrs systems;
    in {
        # Links every skill in ./skills for the agents that read ~/.agents/skills (Codex) and the
        # ones that read ~/.claude/skills (Claude Code, opencode). Skills installed with
        # `npx skills add` are not here, so they stay writable and unmanaged.
        homeModules.default = {lib, ...}: let
            names = lib.attrNames (lib.filterAttrs (_: type: type == "directory") (builtins.readDir ./skills));

            roots = [
                ".agents/skills"
                ".claude/skills"
            ];

            # The tests sit inside each skill but are not part of what an agent installs.
            installable = name:
                builtins.path {
                    inherit name;
                    path = ./skills/${name};
                    filter = path: _type: baseNameOf path != "tests";
                };
        in {
            home.file = lib.listToAttrs (
                lib.concatMap (
                    name:
                        map (root: {
                            name = "${root}/${name}";
                            value.source = installable name;
                        })
                        roots
                )
                names
            );
        };

        # `nix develop` gives every tool that `task` and the git hooks call.
        devShells = forEachSystem (
            system: let
                pkgs = nixpkgs.legacyPackages.${system};
            in {
                default = pkgs.mkShell {
                    # Nix puts the Python packages of its tools (semgrep) on PYTHONPATH, which breaks the
                    # uv-managed virtualenv. The tools are wrapped, so they do not need it.
                    shellHook = "unset PYTHONPATH";

                    packages = with pkgs; [
                        # Task runner, git hooks (hk with its pkl config reader) and commit linting.
                        go-task
                        hk
                        (import ./nix/pkl.nix {inherit pkgs system;})
                        cocogitto

                        # Python: uv installs the dependencies and pytest, ruff and ty check the code.
                        python3
                        uv
                        ruff
                        ty

                        # The local Postgres that holds the eval history (task db-start).
                        postgresql

                        # The local Postgres that holds the eval history (task db-start).
                        postgresql

                        # Formatters and linters for the other languages.
                        alejandra
                        statix
                        deadnix
                        biome
                        taplo
                        dprint
                        rumdl
                        yamlfmt
                        actionlint
                        zizmor
                        typos

                        # Vulnerability scanners.
                        osv-scanner
                        gitleaks
                        nixpkgs-semgrep.legacyPackages.${system}.semgrep
                    ];
                };
            }
        );
    };
}
