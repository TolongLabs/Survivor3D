# Repository skills

Canonical definitions live in `.agents/skills/`. Relative directory symlinks in `.claude/skills/` give Claude Code access to the same files. Edit the canonical files only.

| Situation                                                          | Skill                                                    |
| ------------------------------------------------------------------ | -------------------------------------------------------- |
| Game fails to launch, map load changes, or smoke-test verification | [game-smoke](../../.agents/skills/game-smoke/SKILL.md)   |
| Reviewing a branch or preparing a pull request                     | [ship-review](../../.agents/skills/ship-review/SKILL.md) |

When adding a skill, create a descriptive directory and a `SKILL.md` with frontmatter containing `name` and `description`. Create a relative Claude alias using `ln -s ../../.agents/skills/<name> .claude/skills/<name>`. Verify each alias resolves to the canonical directory.
