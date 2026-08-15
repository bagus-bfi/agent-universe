# Agent Universe

A source-controlled collection of reusable agent skills for Codex and Claude Code.

## Repository status

The first skill, `prd-to-implementation`, is currently specified and planned but not yet implemented. Its source package will live at:

```text
skills/prd-to-implementation/
└── SKILL.md
```

Installation commands below become usable after that directory has been implemented.

The workflow is FSD-centered: provide an FSD link for direct analysis, or provide a PRD link to discover its FSDs. A PRD with one FSD is selected automatically; a PRD with multiple FSDs pauses so you can choose the implementation unit. A PRD with no FSD cannot produce an execution-ready handoff.

## Clone the collection

```bash
git clone git@github.com:bagus-bfi/agent-universe.git
cd agent-universe
AGENT_UNIVERSE_DIR="$PWD"
```

Keep `AGENT_UNIVERSE_DIR` set in the terminal while following one of the installation options below.

## Install in Codex

### Personal installation

Use this when the skill should be available in every repository:

```bash
mkdir -p "$HOME/.agents/skills"
ln -s "$AGENT_UNIVERSE_DIR/skills/prd-to-implementation" \
  "$HOME/.agents/skills/prd-to-implementation"
```

Verify the installation:

```bash
test -f "$HOME/.agents/skills/prd-to-implementation/SKILL.md"
```

Codex detects skill changes automatically. If it does not appear, restart Codex. In Codex CLI or the IDE extension, run `/skills` or mention it explicitly:

```text
$prd-to-implementation analyze this Confluence FSD or PRD: <FSD_OR_PRD_URL>
```

### Project installation

Use this when the skill should be available only inside one repository:

```bash
TARGET_REPO_DIR="/absolute/path/to/your-project"
mkdir -p "$TARGET_REPO_DIR/.agents/skills"
ln -s "$AGENT_UNIVERSE_DIR/skills/prd-to-implementation" \
  "$TARGET_REPO_DIR/.agents/skills/prd-to-implementation"
```

Codex scans `.agents/skills` from the current directory up to the repository root.

See the [official OpenAI skill documentation](https://learn.chatgpt.com/docs/build-skills) for discovery locations and invocation behavior.

## Install in Claude Code

### Personal installation

Use this when the skill should be available in every repository:

```bash
mkdir -p "$HOME/.claude/skills"
ln -s "$AGENT_UNIVERSE_DIR/skills/prd-to-implementation" \
  "$HOME/.claude/skills/prd-to-implementation"
```

Verify the installation:

```bash
test -f "$HOME/.claude/skills/prd-to-implementation/SKILL.md"
```

Invoke the skill explicitly in Claude Code:

```text
/prd-to-implementation analyze this Confluence FSD or PRD: <FSD_OR_PRD_URL>
```

Claude Code can also invoke it automatically when the request matches the skill description. If the top-level skills directory was created after Claude Code started and the skill does not appear, restart Claude Code.

### Project installation

Use this when the skill should be available only inside one repository:

```bash
TARGET_REPO_DIR="/absolute/path/to/your-project"
mkdir -p "$TARGET_REPO_DIR/.claude/skills"
ln -s "$AGENT_UNIVERSE_DIR/skills/prd-to-implementation" \
  "$TARGET_REPO_DIR/.claude/skills/prd-to-implementation"
```

See the [official Claude Code skill documentation](https://code.claude.com/docs/en/slash-commands) for discovery, live reload, and invocation behavior.

## Runtime prerequisite

`prd-to-implementation` requires an authenticated Atlassian MCP connection that can read the selected FSD, its linked PRD context, and child user-story pages. Confirm that Atlassian tools are available in the chosen agent before invoking the skill.

## Updating installed skills

Because the installations above use symlinks, pull the latest repository changes to update them:

```bash
cd "$AGENT_UNIVERSE_DIR"
git pull --ff-only
```

## Design documents

- [Skill design](docs/superpowers/specs/2026-08-15-prd-to-implementation-skill-design.md)
- [Implementation plan](docs/superpowers/plans/2026-08-15-prd-to-implementation-skill.md)
