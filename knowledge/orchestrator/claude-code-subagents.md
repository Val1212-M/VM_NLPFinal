# Delegating with Claude Code subagents

Source: Claude Code docs, Subagents: https://code.claude.com/docs/en/sub-agents

## Facts
- Project subagents live in `.claude/agents/*.md`. When names clash, priority is managed settings >
  `--agents` CLI flag > `.claude/agents/` > `~/.claude/agents/` > plugins.
- Claude Code watches `.claude/agents/` and picks up file changes within seconds, with no restart.
- Ways to invoke a subagent:
  - **Automatic delegation:** Claude picks a subagent based on its `description`.
  - **@-mention:** `@agent-<name>` runs that subagent for one task.
  - **Whole session:** `claude --agent orchestrator` makes the main thread take on that agent's
    prompt, tools and model.
- Run as the main thread with `claude --agent`, an agent can restrict which subagents it spawns via
  `Agent(agent_type)` in `tools`. In a subagent definition, the type list is ignored.
- **Depth limit:** by default subagents can nest up to three layers below the main conversation.
  At the limit, the `Agent` tool is withheld. Configure it with `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`.
- A subagent starts with its own context: its system prompt (the file body), CLAUDE.md (unless
  `omitClaudeMd`), and the **full content of skills named in its `skills` field**. It does not see
  the parent conversation. **Put everything it needs in the delegation prompt.**
- The subagent's final message comes back to the parent as the result. Ask for a concise, structured
  report.

## Delegation prompt template
```
Task: <one sentence>
Context: <files, decisions, constraints: static-only, résumé stays in browser>
Inputs: <paths>   Outputs: <paths + format>
Done when: <acceptance checks>
Report: summary, files changed, open questions (≤ 15 lines)
```
