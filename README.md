# xylem-toolkit

Agent toolkit for xylem-gateway: skills and MCP servers, maintained independently, loaded on demand.

## Structure

```
toolkit/
├── router/
│   └── SKILL.md          # Intent router (light model, always loaded)
├── ponytail/
│   ├── SKILL.md          # Lazy senior dev mode (work model)
│   ├── review/
│   │   └── SKILL.md      # PR/diff review
│   ├── audit/
│   │   └── SKILL.md      # Whole repo audit
│   └── debt/
│       └── SKILL.md      # shortcut: comment harvester
└── mcp/
    └── ...               # MCP servers (future)
```

## How it works

1. Agent connects to xylem-gateway
2. Gateway's light model runs the `router` skill to judge intent
3. Router returns which skill to load and which model tier to use
4. Agent fetches the skill from `/api/toolkit/:name`
5. Work model executes with the skill injected

## Skills

| Skill | Purpose | Model tier |
|-------|---------|------------|
| router | Intent routing | light |
| ponytail | Lazy senior dev coding | work |
| ponytail-review | PR/diff review | work |
| ponytail-audit | Repo audit | work |
| ponytail-debt | Shortcut harvesting | work |

## Adding a skill

1. Create a directory with the skill name
2. Write `SKILL.md` with frontmatter (name, description) and body
3. Update the router's intent mapping table
4. Submit a PR

## Version

Skills are versioned with the repository. Agents always fetch the latest.
