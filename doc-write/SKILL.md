---
name: doc-write
description: Write documentation that answers real questions — README, API docs, inline comments
tier: work
domain: docs
actions: [write]
scope: task
tags: [documentation, clarity]
---

# Doc Write

A reminder to write documentation that helps the reader, not documentation that just exists.

## When to use

- Writing a README
- Documenting an API
- Adding inline comments to complex code
- Writing a design doc or RFC

## The reminder

Before you write, pause and ask:

**"What question is the reader trying to answer, and does my doc answer it?"**

If you're writing "because we should have docs," stop. That's documentation theater.

## The reader's questions

Every doc should answer at least one of these:

| Doc type | Reader's question |
|----------|-------------------|
| README | "What is this and how do I use it?" |
| API docs | "What does this endpoint do and what does it return?" |
| Inline comment | "Why is this code here? What non-obvious thing does it do?" |
| Design doc | "Why did we choose this approach? What alternatives did we consider?" |
| Changelog | "What changed and do I need to do anything?" |

If your doc doesn't answer one of these, delete it.

## README structure

Answer in order:

1. **What is this?** (one sentence)
2. **How do I install it?** (copy-paste command)
3. **How do I use it?** (minimal working example)
4. **Where do I learn more?** (link to full docs)

Bad README: starts with architecture diagrams and design philosophy
Good README: starts with `npm install foo` and a 5-line example

## API docs

Every endpoint needs:

- **What it does** (one sentence)
- **Parameters** (name, type, required, description)
- **Returns** (success shape, error shapes)
- **Example** (request + response)

Bad: "Returns user data"
Good: "Returns the user object. 404 if not found, 403 if not authorized."

## Inline comments

Comment the **why**, not the **what**.

Bad:
```go
// Increment counter
counter++
```

Good:
```go
// Increment counter to track retry attempts; circuit breaker trips after 3
counter++
```

If the code is self-explanatory, don't comment it. If it's not, explain why it's not obvious.

## Examples

Input: "Write a README for this library"
→ Reminder: What does the user want to know first? (Install + minimal example, not your design philosophy)

Input: "Document this API endpoint"
→ Reminder: What does it return on success? On error? What do the errors mean?

Input: "Add comments to this function"
→ Reminder: Comment the why, not the what. If the code is obvious, don't comment it.

## Rules

- If the doc doesn't answer a question, delete it
- Examples are worth more than descriptions
- Keep it current — stale docs are worse than no docs
- Write for the reader, not for yourself
