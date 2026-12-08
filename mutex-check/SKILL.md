---
name: mutex-check
description: Mutual exclusion and conflict detection for specs, rules, code, and designs
tier: work
domain: review
actions: [analyze]
scope: task
tags: [governance, consistency]
---

# Mutex Check

Before finalizing any spec, rule set, API contract, config schema, or design doc, run a mutex check: enumerate every rule/option/branch, and verify no two of them can be true at the same time while producing contradictory outcomes.

## When to trigger

- Writing a PRD, spec, governance doc, or style guide
- Adding a config field, feature flag, or enum value
- Designing branching logic (if/else, switch, state machine)
- Defining validation rules or admission criteria
- Reviewing someone else's spec or rule set

## How to check

### 1. Enumerate the space

List every rule, option, branch, or state. Be exhaustive — the one you skip is the one that conflicts.

### 2. Pairwise conflict scan

For every pair (A, B), ask:

- Can A and B both be true at the same time?
- If yes, do they produce contradictory outcomes?
- If contradictory, which one wins? Is that written down?

### 3. Coverage check

For every possible input/state, is there exactly one rule that handles it?

- **Gap**: no rule covers it → undefined behavior
- **Overlap**: two rules cover it → ambiguity, needs priority order
- **Conflict**: two rules cover it and disagree → bug

### 4. Boundary check

Rules that reference each other (exceptions, overrides, fallbacks) must form a DAG. Cycles = deadlock or undefined precedence.

## Output format

```
# Mutex Check: <subject>

## Rules enumerated
1. <rule A>
2. <rule B>
3. <rule C>

## Conflicts found
| Rule A | Rule B | Conflict | Resolution |
|--------|--------|----------|------------|
| A1 | B2 | Both true when X, outcomes differ | A wins, written in section Y |

## Gaps found
| State | No rule covers | Fix |
|-------|---------------|-----|
| Z | Yes | Add rule C4 |

## Verdict
- [ ] No conflicts, no gaps — proceed
- [ ] Conflicts found, all resolved with explicit priority
- [ ] Conflicts found, unresolved — do not proceed
```

## Examples

Input: "Review this admission criteria doc"
→ Check: every criterion vs every other criterion for overlap/contradiction

Input: "I'm adding a new config field `timeout`"
→ Check: timeout vs retry_count vs max_duration — can timeout > max_duration? What wins?

Input: "Write a PRD for a caching layer"
→ Check: TTL vs ETag vs manual invalidation — which takes precedence? Can TTL expire while ETag is still valid?

## Rules

- Never skip enumeration. The conflict is always in the pair you didn't check.
- "I'll handle it in code" is not a resolution. The spec must say which wins.
- Every exception to a rule is a new rule — it must also pass the pairwise check.
- If you find yourself writing "it depends" without specifying what it depends on, that's an unresolved conflict.
