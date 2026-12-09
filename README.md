# xylem-toolkit

Agent toolkit for xylem-gateway: skills and MCP servers, maintained independently, loaded on demand.

## Inspiration

This toolkit draws inspiration from the [ponytail](https://github.com/anthropics/ponytail) project by Anthropic, which pioneered the concept of lightweight, composable agent skills. We've adapted and extended these ideas for our gateway architecture.

Contribution rules, admission criteria, and the tag vocabulary live in [GOVERNANCE.md](GOVERNANCE.md). Read it before proposing a skill.

## Structure

```
toolkit/
├── catalog.json          # Skill index: name, path, description, triggers, tier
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
2. Agent fetches `catalog.json` once (small, cached) — names + one-line descriptions + triggers only
3. Gateway's light model runs the `router` skill against the catalog to judge intent
4. Only on a match: the skill's SKILL.md is fetched on demand — never a full download
5. Work model executes with the skill injected

## On-demand loading

Agents only ever hold two things locally: the catalog (a few KB) and the router. Individual skills are fetched via `GET /api/toolkit/:name` only when the router matches one, and can be re-fetched on version change. A toolkit with 100 skills costs the agent the same startup weight as one with 5.

## Shared local cache

All agents on the same machine share one cache directory so a skill is downloaded at most once:

```
~/.xylem/toolkit/
├── catalog.json                    # cached catalog
├── catalog.etag                    # ETag returned with the catalog
├── router/SKILL.md
└── skills/
    └── ponytail-review@<content-hash>.md
```

Cache rules:

1. **Catalog: ETag, never TTL.** On startup the agent sends `If-None-Match: <catalog.etag>` to `GET /api/toolkit`. `304 Not Modified` → keep the local catalog; `200 OK` → replace catalog + etag. This avoids the stale-window race where a skill is updated but a TTL-cached catalog still points at the old hash. There is no TTL anywhere in the cache design.
2. Skill files are stored content-addressed: `<name>@<sha256[:12]>.md`. The hash comes from the catalog entry, so a version bump produces a new filename and old versions simply become garbage.
3. On cache hit (file exists and hash matches the catalog), zero network calls.
4. Concurrent agents: download to `<file>.tmp-<pid>` then atomic rename; last writer wins, readers never see a partial file.
5. No lock files, no background GC. Stale entries cost only disk and can be cleaned by `xylem toolkit prune` (future).

## Skills

See `catalog.json` for the live list. Current set:

| Skill | Purpose | Model tier |
|-------|---------|------------|
| router | Intent routing | light |
| ponytail | Lazy senior dev coding | work |
| ponytail-review | PR/diff review | work |
| ponytail-audit | Repo audit | work |
| ponytail-debt | Shortcut harvesting | work |
| mutex-check | Conflict & mutual exclusion detection | work |
| debug | Systematic debugging — reproduce, isolate, fix, verify | work |
| test-write | Write tests that actually catch bugs | work |
| doc-write | Documentation that answers real questions | work |

## Adding a skill

1. Read [GOVERNANCE.md](GOVERNANCE.md) — check your skill against the admission criteria and the duplicate rules first.
2. Create a directory with the skill name
3. Write `SKILL.md` with frontmatter (name, description) and body
4. Add one entry to `catalog.json` (name, path, description, triggers, tier, domain, actions, tags) — no router changes needed
5. Run `python3 scripts/validate-catalog.py` — it enforces the governance rules
6. Submit a PR

## Version

Skills are versioned with the repository. Agents always fetch the latest.
