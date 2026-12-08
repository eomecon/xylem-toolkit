---
name: mutex-check
description: Reminds you to check for conflicts and completeness before finalizing specs, rules, or multi-place code changes
tier: work
domain: review
actions: [analyze]
scope: task
tags: [governance, consistency]
---

# Mutex Check

A reminder, not an audit. When you're about to write rules, change config, or modify something that appears in several places, this skill nudges you to pause and check before you commit.

**Trigger when:**
- Writing a PRD, spec, governance doc, or style guide
- Adding a config field, feature flag, or enum value
- Designing branching logic (if/else, switch, state machine)
- Defining validation rules or admission criteria
- **Changing something that exists in more than one place** (Part B)

---

# Part A — Rule conflict reminder

Before you write that rule down, pause and ask:

**"Can any two of these rules be true at the same time and disagree?"**

You don't need a formal table. You just need to notice that rule A says "default is 8080" and rule B says "default is auto-assigned" — and ask which one actually wins.

## Quick scan

Mentally list the rules you're about to write. For each pair, one question:

> Can both be true? Do they contradict? Which wins?

If the answer is "hmm, not sure" — that's the conflict. Write it down, decide who wins, then continue.

## Coverage

For the inputs you care about, is there exactly one rule? Watch for:
- A state no rule covers (gap)
- A state two rules cover (overlap)
- A state two rules cover and disagree on (conflict)

## Boundary

If rules reference each other (A overrides B, B falls back to C), trace the chain. Does it ever loop back? A cycle = deadlock.

---

# Part B — Change impact reminder

Before you edit that symbol, pause and ask:

**"Where else does this appear, and did I account for all of them?"**

## The moment to pause

You're about to rename `timeout` to `timeout_seconds`. You already know about `config.go` and `handler.go`. This is the moment to stop and ask: where else?

## Quick search

```
grep -rn "timeout" .
```

Look at what comes back. Then ask: "Is there anywhere this could appear that grep wouldn't catch?"

- Aliased imports (`import { timeout as t }`)
- String concatenation (`"time" + "out"`)
- Generated code (check the template, not the output)
- Different casing (`Timeout`, `TIMEOUT`)
- Comments and documentation
- Error messages and log strings
- URLs and external references

## The completeness question

Before you mark it done, ask:

**"If someone uses this tomorrow, will they hit the old behavior?"**

If the answer is "maybe," you missed a spot. Find it now.

## Quick verification

- [ ] Every grep hit accounted for (changed or explicitly skipped)
- [ ] Build passes
- [ ] Tests pass
- [ ] Docs and comments updated

---

## Examples

Input: "Review this admission criteria doc"
→ Part A reminder: pause, list the criteria, ask if any two can conflict

Input: "I'm adding a new config field `timeout`"
→ Part A reminder: timeout vs retry_count vs max_duration — can timeout > max_duration?

Input: "Rename `timeout` to `timeout_seconds`"
→ Part B reminder: grep first, ask "could there be one more place?", then edit

Input: "Change the default port from 8080 to 10178"
→ Part B reminder: where else does 8080 appear? docs? examples? tests? Docker?

---

## The only rule

**Pause before you commit.** Not after. Not "later." The pause is the skill.
