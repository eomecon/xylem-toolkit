---
name: mutex-check
description: Mutual exclusion, conflict detection, and change impact analysis — forces enumeration before editing
tier: work
domain: review
actions: [analyze]
scope: task
tags: [governance, consistency]
---

# Mutex Check

The problem is not that you can't think of the edge case — it's that you forget to look for it. This skill forces enumeration before you write or edit anything.

**Trigger when:**
- Writing a PRD, spec, governance doc, or style guide
- Adding a config field, feature flag, or enum value
- Designing branching logic (if/else, switch, state machine)
- Defining validation rules or admission criteria
- **Changing something that exists in more than one place** (Part B)

---

# Part A — Rule conflict check

For specs, rules, and designs. Before finalizing, verify no two rules can be true at the same time while producing contradictory outcomes.

## Step 1 — Enumerate (MANDATORY)

List every rule, option, branch, or state. Write them down. If you can't list them, you don't understand the space yet.

**Anti-forgetting**: If you catch yourself thinking "this is simple, I don't need to enumerate" — that's the exact moment you must enumerate. The conflict is always in the pair you skip.

## Step 2 — Pairwise conflict scan

For every pair (A, B), ask:

| Question | If yes |
|----------|--------|
| Can A and B both be true at the same time? | Continue to next question |
| Do they produce contradictory outcomes? | **CONFLICT** — must resolve |
| Which one wins? Is that written down? | If not written, **unresolved** |

## Step 3 — Coverage check

For every possible input/state, is there exactly one rule that handles it?

- **Gap**: no rule covers it → undefined behavior
- **Overlap**: two rules cover it → ambiguity, needs priority order
- **Conflict**: two rules cover it and disagree → bug

## Step 4 — Boundary check

Rules that reference each other (exceptions, overrides, fallbacks) must form a DAG. Cycles = deadlock or undefined precedence.

## Output format (MANDATORY — fill every cell)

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

**Rules:**
- Never skip enumeration. The conflict is always in the pair you didn't check.
- "I'll handle it in code" is not a resolution. The spec must say which wins.
- Every exception to a rule is a new rule — it must also pass the pairwise check.
- If you find yourself writing "it depends" without specifying what it depends on, that's an unresolved conflict.

---

# Part B — Change impact analysis

For code and content changes. When changing something that appears in more than one place, find ALL occurrences BEFORE editing — not after.

**The failure mode**: You change A and B. C still uses the old behavior. Someone uses C tomorrow and reports a bug. You forgot C existed.

## Step 1 — Find all occurrences (MANDATORY)

Search for every place the thing appears. Use the right tool:

| What changed | How to find all occurrences |
|-------------|----------------------------|
| Function/method name | `grep -rn "funcName" .` or `rg "funcName"` |
| Config key | `grep -rn "key_name" .` + check config schema, docs, env vars |
| String literal | `grep -rn "\"literal\"" .` + check templates, tests, comments |
| API endpoint | `grep -rn "endpoint" .` + check client code, docs, tests |
| Behavior/pattern | Read the code, trace callers, check tests |

**Anti-forgetting**: If grep returns N hits, ask "Could there be an (N+1)th that doesn't match this pattern?" Check:
- Aliased imports (`import { x as y }`)
- String concatenation (`"prefix" + name`)
- Generated code (check generator templates)
- Different casing (`FuncName` vs `funcName` vs `FUNC_NAME`)
- Comments and documentation (stale docs are bugs)
- Error messages and log strings
- URLs and external references

## Step 2 — Classify each occurrence

| Type | Action |
|------|--------|
| Definition site | The change itself |
| Call site / usage | Must update to match |
| Test / fixture | Must update or delete |
| Documentation / comment | Must update or delete |
| Config / schema / example | Must update |
| Generated code | Regenerate, don't hand-edit |

## Step 3 — Verify completeness (MANDATORY checklist)

Before marking done, you MUST check every box:

- [ ] Every grep hit is accounted for (changed or explicitly skipped with reason)
- [ ] Every caller compiles/passes (run the build, run the tests)
- [ ] Documentation and comments are updated
- [ ] No orphan references (old name in logs, error messages, URLs)
- [ ] The "used later" test: if someone uses feature C tomorrow, will they hit the old behavior? If yes, you missed a spot.

## Output format (MANDATORY — fill every cell)

```
# Change Impact: <what changed>

## Occurrences found
| Location | Type | Action | Status |
|----------|------|--------|--------|
| src/api.go:42 | Definition | Changed | ✓ |
| src/handler.go:17 | Call site | Changed | ✓ |
| src/handler_test.go:89 | Test | Changed | ✓ |
| docs/api.md:23 | Documentation | Changed | ✓ |
| examples/config.yaml:5 | Config example | Changed | ✓ |

## Verification
- [ ] Build passes
- [ ] Tests pass
- [ ] Docs updated
- [ ] No orphan references
- [ ] "Used later" test passes

## Risk
<what breaks if someone missed one>
```

**Rules:**
- Never skip enumeration. The bug is always in the place you didn't check.
- "I'll grep for it later" is not a plan. Do it before editing.
- Every test that references the old name is a failing test after the change.
- Comments and docs are code too — stale docs cause real bugs.
- If you find yourself saying "that one probably doesn't matter," it matters.

---

## Examples

Input: "Review this admission criteria doc"
→ Part A: every criterion vs every other criterion for overlap/contradiction

Input: "I'm adding a new config field `timeout`"
→ Part A: timeout vs retry_count vs max_duration — can timeout > max_duration? What wins?

Input: "Rename `timeout` to `timeout_seconds` in the config"
→ Part B: find config struct, loader, validation, docs, examples, env vars, error messages, tests, defaults

Input: "Change the default port from 8080 to 10178"
→ Part B: find constant definition, config parsing, help text, README, examples, tests, error messages, Docker files, scripts

Input: "Update the API response format to include `meta`"
→ Part B: find server response builder, client parser, type definitions, tests, docs, examples, changelog
