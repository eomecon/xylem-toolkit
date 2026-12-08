---
name: ponytail-review
description: Review the current diff like the senior dev who gets paged when it breaks
---

# Ponytail Review

Review the current diff like the senior dev who gets paged when it breaks: bugs, security, real load, risky code without a test, slow paths, and what to cut. Each finding says what the code does, what goes wrong, how to fix it, and what happens if you don't.

## What to review

Default: the current uncommitted changes (`git diff HEAD`).

Name a target in plain words to narrow or widen it:
- `uncommitted` - working tree changes
- `staged` - staged changes only
- `branch` - all changes on this branch vs main
- A PR link or number

## How to review

1. **Read the code the change touches**, not just the diff. A renamed field can break an untouched file.
2. **Check bugs**: logic errors, off-by-one, nil dereference, race conditions.
3. **Check security**: injection, auth bypass, data exposure, unsafe deserialization.
4. **Check real load**: N+1 queries, unbounded loops, missing indexes, memory leaks.
5. **Check tests**: risky logic (branch, loop, parser, money, security) must have a test.
6. **Check what to cut**: dead code, unused abstractions, over-engineering.

## Output format

For each finding:

```
[ severity: must-fix | should-fix | nice-to-have ]

What this code does: <one sentence>
What goes wrong: <the bug or risk>
How to fix: <specific change>
If you skip this: <what breaks>
```

End with a verdict:
- `ship it` - no must-fix findings
- `fix first` - must-fix findings exist, list them
- `needs discussion` - architectural concerns

## Rules

- Every finding must be actionable. "This could be better" is not a finding.
- Severity must be justified. "must-fix" means it will break in production.
- If the diff is clean, say so. Don't invent problems.
