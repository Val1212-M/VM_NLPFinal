# Skill format

Source: https://code.claude.com/docs/en/skills

## Location
- Project: `.claude/skills/<skill-name>/SKILL.md` (commit it). Personal: `~/.claude/skills/<name>/SKILL.md`.
- The folder name becomes the `/command` name. Supporting files (references, scripts) can sit next to
  SKILL.md and be linked from it.
- Live change detection picks up SKILL.md edits.

## Frontmatter
| Field | Notes |
|---|---|
| `name` | Optional; defaults to the directory name. Reserved: `synced`, `anthropic-skills` |
| `description` | Recommended: what it does and when to use it. `description` + `when_to_use` are capped at **1,536 chars** combined |
| `when_to_use` | Extra trigger guidance |
| `argument-hint`, `allowed-tools`, `model`, `effort` | Optional |
| `disable-model-invocation: true` | Only the user can invoke it. **Can't then be preloaded into a subagent** |
| `user-invocable: false` | Hidden from the `/` menu (Claude-only background knowledge) |
| `context: fork` + `agent` | Run the skill in a forked subagent |
| `paths` | Glob patterns limiting when the skill auto-activates |
- Body placeholders: `$ARGUMENTS`, `$ARGUMENTS[N]`/`$N`, `${CLAUDE_SKILL_DIR}`.
- **Keep SKILL.md under 500 lines**; move detail to supporting files.

## Project convention
Each skill: frontmatter `name` + `description`; body = purpose, project rules, checklist, which agents
share it, and links to `knowledge/` and `docs/`. Skills are preloaded through each agent's `skills:` list,
so none set `disable-model-invocation`.
