# Legacy agent files

This directory is retained for owner review and migration history. It is not authoritative and must not be used as a second lifecycle architecture.

The canonical lifecycle configuration and command architecture are:

- `.github/agents/development-lifecycle.agent.md` — orchestration and routing.
- `.github/prompts/` — user-facing slash-command wrappers.
- `.github/skills/` — common state handling and phase-specific procedures.
- `.github/agent-config/` — project context, workflow, tool policy, quality gates, and the sole state/dependency schema.

Useful phase guidance from the legacy prompt files was compared with and retained in the corresponding `.github/skills/` and templates. Legacy files are intentionally preserved unchanged for owner review. Do not edit them as active instructions; submit changes to the canonical `.github/` files instead.
