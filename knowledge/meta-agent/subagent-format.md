# Subagent file format

Source: https://code.claude.com/docs/en/sub-agents

## File
`.claude/agents/<name>.md`: YAML frontmatter between `---` lines (the first line must be `---`),
then a Markdown body that becomes the subagent's **system prompt**. Subfolders are allowed; identity
comes only from `name`.

## Frontmatter fields
| Field | Req | Notes |
|---|---|---|
| `name` | yes | lowercase-hyphen id. A file without `name` is skipped |
| `description` | yes | When Claude should delegate. Drives automatic delegation, so be specific |
| `tools` | no | Comma string or YAML list. Inherits all tools if omitted. Use `skills`, not `Skill`, to preload skills |
| `disallowedTools` | no | Denylist |
| `model` | no | `sonnet`, `opus`, `haiku`, `fable`, a full model ID, or `inherit` |
| `skills` | no | Skills whose **full content** is preloaded at start-up (up to 32). Can't preload skills with `disable-model-invocation: true` |
| `color` | no | red, blue, green, yellow, purple, orange, pink, cyan |
| `permissionMode`, `maxTurns`, `mcpServers`, `hooks`, `memory`, `background`, `effort`, `isolation`, `initialPrompt`, `omitClaudeMd` | no | Advanced |
- Field names are camelCase; **unknown fields are silently ignored** (check your spelling).
- Subagents load CLAUDE.md unless `omitClaudeMd: true`.

## Model choice (project policy)
- **opus**: deep reasoning or a high cost of error (orchestration, team design, NLTK/spaCy
  linguistic decisions).
- **sonnet**: most engineering, review and writing work.
- **haiku**: narrow, well-specified, config-heavy tasks (Netlify config).
