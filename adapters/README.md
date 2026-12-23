# Harness adapters

The portable [skill](../skills/risk-evidence/SKILL.md) is the integration contract. Install the CLI separately so it is on the harness's PATH. Register the complete skill directory (including references) using the host's skill installation mechanism, or provide the skill instructions to your host manually.

Typical host invocation styles (subject to installed host/version):

| Host | Example request |
|---|---|
| Codex | `$risk-evidence analyze this system` |
| Claude Code | `/risk-evidence review previous runs` |
| Pi | `/skill:risk-evidence analyze this system` |

These are natural-language skill invocations, not separate CLI binaries. Exact installation and invocation depend on the host. No host-specific adapter has been end-to-end tested here. The deterministic CLI remains the authority for command semantics and stage gates.
