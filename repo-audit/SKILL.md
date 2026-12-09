---
name: repo-audit
description: Audit the whole repo, findings ranked most important first
---

# Repo Audit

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

## Findings (ranked)

### 1. <title>
[ severity: critical | high | medium | low ]
<what, where, why it matters, how to fix>

### 2. ...

## Summary
- Critical: N
- High: N
- Medium: N
- Low: N
- Recommended first fix: <which one and why>
```

## Rules

- Map before ranking. You cannot rank what you do not understand.
- Every finding must point to a file and line.
- "Could be better" is not a finding.
