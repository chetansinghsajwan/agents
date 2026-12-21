{
    description = "Agent skills";

    outputs = {self}: {
        # Links every skill in ./skills for the agents that read ~/.agents/skills (Codex) and the
        # ones that read ~/.claude/skills (Claude Code, opencode). Skills installed with
        # `npx skills add` are not here, so they stay writable and unmanaged.
        homeModules.default = {lib, ...}: let
            names = lib.attrNames (lib.filterAttrs (_: type: type == "directory") (builtins.readDir ./skills));

            roots = [
                ".agents/skills"
                ".claude/skills"
            ];
        in {
            home.file = lib.listToAttrs (
                lib.concatMap (
                    name:
                        map (root: {
                            name = "${root}/${name}";
                            value.source = ./skills/${name};
                        })
                        roots
                ) names
            );
        };
    };
}
