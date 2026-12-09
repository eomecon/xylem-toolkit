# xylem-toolkit

Agent toolkit for xylem-gateway: skills and MCP servers, maintained independently, loaded on demand.

## Inspiration

This toolkit draws inspiration from the [ponytail](https://github.com/anthropics/ponytail) project by Anthropic, which pioneered the concept of lightweight, composable agent skills. We've adapted and extended these ideas for our gateway architecture.

Contribution rules, admission criteria, and the tag vocabulary live in [GOVERNANCE.md](GOVERNANCE.md). Read it before proposing a skill.

## Structure

```
toolkit/
├── <name>.xskill         # One skill per file (see "Skill format")
├── router/
│   └── SKILL.md          # Intent router template ({{catalog}} placeholder)
├── scripts/              # catalog-era tooling, superseded — see "Adding a skill"
├── GOVERNANCE.md
└── README.md
```

## Skill format

Each skill is a single `<name>.xskill` file — xylem-skill v1, not Anthropic's `SKILL.md`:

```
--- xylem-skill v1 ---
{"name": "debug", "summary": "...", "triggers": ["debug", "调试"], "tier": "work", ...}
--- body ---

Intro prose lives here.

:::section id=when title="When to use" always
- Something is broken and you don't know why
:::

:::section id=examples title="Examples" when="*.go"
Go-specific guidance.
:::
```

- The header is JSON, parsed with unknown fields rejected — a misspelled key fails
  loudly instead of being silently ignored the way YAML would.
- The body is fenced into sections. Each section has its own id and its own hash, so
  editing one section does not invalidate the others.
- `?section=` selection exists in the format (`Skill.Select`) but is not exposed by
  the gateway yet — on demand, when something needs it.
- Cross-repository reuse: `"include": ["other-repo!skill#section"]`. One level only,
  never recursive, so a cycle cannot form. The gateway resolves the source; the
  format itself has no network code.

## How it works

1. Agent connects to xylem-gateway
2. Agent fetches `GET /api/toolkit` once (small, cached) — names + one-line descriptions + triggers only
3. Gateway's light model runs the `router` skill against the catalog to judge intent
4. Only on a match: the skill body is fetched on demand — never a full download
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

See the `*.xskill` files for the live list. Current set:

| Skill | Purpose | Model tier |
|-------|---------|------------|
| lazy-coding | Lazy senior dev — the smallest complete change | work |
| code-review | PR/diff review: bugs, security, load, missing tests | work |
| repo-audit | Whole repo audit | work |
| debt-harvest | Shortcut/comment harvesting | work |
| mutex-check | Conflict & mutual exclusion detection | work |
| debug | Systematic debugging — reproduce, isolate, fix, verify | work |
| test-write | Write tests that actually catch bugs | work |
| doc-write | Documentation that answers real questions | work |

`router/SKILL.md` is a template, not a skill: it carries a `{{catalog}}` placeholder
that the gateway fills in, and it is deliberately outside the skill set.

## Adding a skill

1. Read [GOVERNANCE.md](GOVERNANCE.md) — check your skill against the admission criteria and the duplicate rules first.
2. Write `<name>.xskill`: `--- xylem-skill v1 ---`, a JSON header (`name`, `summary`,
   `triggers`, `tier`, `domain`, `actions`, `tags`, optional `include`), `--- body ---`,
   then `:::section` blocks.
3. If you only have an Anthropic-style `SKILL.md`, convert it rather than hand-cutting
   sections: `xylem toolkit convert <dir> --write` (dry run first). It produces a file
   where `Render(Parse(x)) == x`, so the hash and the content agree.
4. Validate by loading it: `xylem toolkit convert <dir>` reports nothing to convert and
   no errors when every file parses and validates.
5. Import into a running gateway: `POST /api/toolkit/sync` (re-imports the directory;
   a failed `git pull` on a read-only mount is a warning, not a failure).
6. Submit a PR.

The `scripts/` directory predates this format (`validate-catalog.py`,
`update-catalog-hashes.py` both target the retired `catalog.json`). Do not run them;
the equivalent checks now live in `internal/skillfile` (`Validate`, `MigrateDir`).

## Version

Skills are versioned with the repository. Agents always fetch the latest.
