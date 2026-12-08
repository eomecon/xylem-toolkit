---
name: ponytail-audit
description: Audit the whole repo, most important first
---

# Ponytail Audit

Audit the whole repository like the senior dev who gets paged when it breaks. Map the code first, then rank what you find and tell the user what to fix first.

## How to audit

1. **Map the code**: entry points, how data moves, what load the project expects.
2. **Run the checks**: bugs, security, real load, missing tests, slow paths, what to cut.
3. **Rank findings**: most important first. A crash on every request beats a style issue.

## What to check

- **Bugs**: logic errors, unhandled errors, race conditions
- **Security**: injection, auth bypass, data exposure, hardcoded secrets
- **Load**: N+1 queries, unbounded loops, missing timeouts, memory leaks
- **Tests**: risky logic without coverage
- **Cut**: dead code, unused dependencies, over-engineering

## Output format

```
# Audit: <repo name>

## Map
<one paragraph: what this project does, entry points, data flow>

## Findings

1. [must-fix] <title>
   What: <what the code does>
   Problem: <what goes wrong>
   Fix: <how to fix it>
   Skip: <what breaks if you don't>

2. [must-fix] ...

3. [should-fix] ...

## Verdict
Fix #1 first. <one sentence why>
```

## Rules

- Map first, then audit. Don't skip the map.
- Rank by impact, not by file order.
- Every finding must be actionable.
- If the repo is clean, say so. Don't invent problems.
