---
name: mutex-check
description: Detect conflicts, gaps, and overlaps in specs, rules, config, and multi-place code changes. Precision over recall.
---

# Mutex Check

Detect conflicts, gaps, and overlaps before they ship. This is a reminder with teeth: when you're about to write rules, change config, or modify something that appears in several places, pause and check — then emit a structured conflict report.

## Trigger when

- Writing a PRD, spec, governance doc, or style guide
- Adding a config field, feature flag, or enum value
- Designing branching logic (if/else, switch, state machine)
- Defining validation rules or admission criteria
- **Changing something that exists in more than one place** (Part B)

## Part A — Rule conflict detection

Before you write that rule down, pause and ask:

**"Can any two of these rules be true at the same time and disagree?"**

You don't need a formal table. You just need to notice that rule A says "default is 8080" and rule B says "default is auto-assigned" — and ask which one actually wins.

### Quick scan

Mentally list the rules you're about to write. For each pair, one question:

> Can both be true? Do they contradict? Which wins?

If the answer is "hmm, not sure" — that's the conflict. Write it down, decide who wins, then continue.

### Coverage

For the inputs you care about, is there exactly one rule? Watch for:
- A state no rule covers (gap)
- A state two rules cover (overlap)
- A state two rules cover and disagree on (conflict)

### Boundary

If rules reference each other (A overrides B, B falls back to C), trace the chain. Does it ever loop back? A cycle = deadlock.

## Part B — Change impact detection

Before you edit that symbol, pause and ask:

**"Where else does this appear, and did I account for all of them?"**

### The moment to pause

You're about to rename `timeout` to `timeout_seconds`. You already know about `config.go` and `handler.go`. This is the moment to stop and ask: where else?

### Tool-use discipline

Your host provides `file_read`/`code_search`-style tools. Use them with intent:

- **Start with grep/code_search** to find all occurrences of the symbol.
- **Then ask**: "Is there anywhere this could appear that grep wouldn't catch?"
  - Aliased imports (`import { timeout as t }`)
  - String concatenation (`"time" + "out"`)
  - Generated code (check the template, not the output)
  - Different casing (`Timeout`, `TIMEOUT`)
  - Comments and documentation
  - Error messages and log strings
  - URLs and external references
- **Do not re-read the same file repeatedly**; one read, then reason.
- **Before reporting a conflict**, establish evidence: read the actual code, confirm the symbol appears in both places, confirm they disagree.

### The completeness question

Before you mark it done, ask:

**"If someone uses this tomorrow, will they hit the old behavior?"**

If the answer is "maybe," you missed a spot. Find it now.

### Quick verification

- [ ] Every grep hit accounted for (changed or explicitly skipped)
- [ ] Build passes
- [ ] Tests pass
- [ ] Docs and comments updated

## Output format (machine-checkable contract)

Emit conflicts as a JSON array. Every conflict must have `path` (or `paths` for multi-file conflicts) and `content`; omit anything you cannot ground in real code.

```json
[
  {
    "type": "conflict | gap | overlap | impact",
    "severity": "critical | high | medium | low",
    "paths": ["config.go", "handler.go"],
    "line": 42,
    "content": "What conflicts, what goes wrong, and what breaks if not fixed.",
    "existing_code": "the conflicting snippets",
    "suggestion_code": "how to resolve",
    "thinking": "evidence gathered: grep hits, call sites checked"
  }
]
```

Type mapping:
- `conflict` — two rules disagree on the same input
- `gap` — no rule covers a state that should be covered
- `overlap` — two rules cover the same state but agree (redundancy)
- `impact` — a change that affects multiple places, listing them

Severity mapping: `critical`/`high` = will cause incorrect behavior or data loss (blocking); `medium` = real defect, lower blast radius; `low` = worth fixing, non-blocking.

After the JSON, end with:
1. **Symbol checklist**: every symbol you searched for, explicitly listed
2. **File checklist**: every file you examined, explicitly listed
3. **Skipped locations**: any place you did not examine, with reason
4. **Summary counts**: conflict/gap/overlap/impact by severity
5. **Recommended first fix**: which conflict and why

## Self-check before emitting (position & reflection)

1. Every `path` exists in the repo; every `line` points at the actual conflicting code — re-read the file if unsure.
2. Every conflict is actionable. "This might conflict" is not a conflict.
3. `suggestion_code` is plausible for this codebase's conventions, not generic advice.
4. The symbol and file checklists are complete, or skipped locations are named explicitly with reasons.

## Examples

Input: "Review this admission criteria doc"
→ Part A: pause, list the criteria, ask if any two can conflict, emit JSON

Input: "I'm adding a new config field `timeout`"
→ Part A: timeout vs retry_count vs max_duration — can timeout > max_duration? Emit JSON

Input: "Rename `timeout` to `timeout_seconds`"
→ Part B: grep first, ask "could there be one more place?", then edit. Emit JSON with impact list

Input: "Change the default port from 8080 to 10178"
→ Part B: where else does 8080 appear? docs? examples? tests? Docker? Emit JSON with impact list

## The only rule

**Pause before you commit.** Not after. Not "later." The pause is the skill.
