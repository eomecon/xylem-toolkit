---
name: debt-harvest
description: Harvest shortcut comments into a ledger, so "later" doesn't become "never"
---

# Debt Harvest

Find all `shortcut:` comments in the codebase and collect them into a ledger. Each shortcut is a known limitation someone deferred. This skill makes sure "later" doesn't become "never".

## What to find

Search for comments in this form:

```
shortcut: <the limit>, <when to upgrade>
```

Examples:
- `shortcut: no pagination, upgrade when >1000 users`
- `shortcut: hardcoded timeout, upgrade when config system lands`
- `shortcut: skips validation, upgrade before public launch`

Also search for TODO comments that indicate deferred work:
- `TODO: ...`
- `FIXME: ...`
- `以后再说`
- `先放着`

## How to search

Use `git grep` to find all occurrences:

```bash
git grep -n "shortcut:" -- "*.go" "*.js" "*.ts" "*.py" "*.rs"
git grep -n "TODO" -- "*.go" "*.js" "*.ts" "*.py" "*.rs"
git grep -n "以后再说\|先放着" -- "*.go" "*.js" "*.ts" "*.py" "*.rs"
```

## Output format

```
# Debt Ledger: <repo name>

## Active shortcuts

| File | Line | Limit | Upgrade when | Age |
|------|------|-------|--------------|-----|
| src/api.go | 42 | no pagination | >1000 users | 3 months |
| src/auth.go | 17 | skips validation | before launch | 1 week |

## TODO items

| File | Line | Description | Age |
|------|------|-------------|-----|
| src/db.go | 89 | Add connection pooling | 2 weeks |

## Summary

- Total shortcuts: N
- Total TODOs: N
- Oldest: X months
- Most common upgrade trigger: "before launch"

## Recommendation

<which shortcuts to address first, based on age and risk>
```

## Rules

- Only collect comments that match the `shortcut:` format or TODO/FIXME markers.
- Skip false positives (documentation about the shortcut system itself).
- Include the file path and line number for each item.
- Calculate age from git blame if possible.
