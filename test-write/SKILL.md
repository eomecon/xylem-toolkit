---
name: test-write
description: Write tests that actually catch bugs — one behavior per test, real assertions
tier: work
domain: coding
actions: [write]
scope: task
tags: [testing, quality]
---

# Test Write

A reminder to write tests that catch bugs, not tests that just increase coverage numbers.

## When to use

- Writing new code that has logic (branches, loops, parsers, money, security)
- Fixing a bug (add a regression test first)
- Reviewing code that lacks tests

## The reminder

Before you write the test, pause and ask:

**"What bug would this test catch if someone broke this code tomorrow?"**

If you can't answer, the test is probably useless.

## Good test principles

### One behavior per test

Bad: one test that creates a user, logs in, posts a comment, and checks the result
Good: four tests, each testing one thing

Why: when it fails, you know exactly what broke.

### Test the behavior, not the implementation

Bad: `expect(mockDb.insert).toHaveBeenCalledWith({name: "foo"})`
Good: `expect(getUser(id).name).toBe("foo")`

Why: implementation changes, behavior doesn't. Tests should survive refactoring.

### Real assertions

Bad: `expect(result).toBeTruthy()`
Good: `expect(result.id).toBe(42)` or `expect(result).toEqual({id: 42, name: "foo"})`

Why: `toBeTruthy()` passes for `{}`, `"false"`, `[]` — none of which are what you want.

### Test edge cases

For every branch, loop, or parser, test:
- Empty input
- Null/undefined (if applicable)
- Boundary values (0, -1, MAX_INT)
- Invalid input
- The exact case that broke before (regression)

## When NOT to test

- Trivial code: getters, setters, simple pass-throughs
- Framework code: don't test that Express routes work
- Third-party code: assume the library works

The rule: **if it has logic, test it. If it's plumbing, don't.**

## Output format

```
# Tests for: <what you built/fixed>

## Test cases
| Test | What it verifies | Would catch |
|------|------------------|-------------|
| should create user with valid input | User creation works | Regression in create logic |
| should reject invalid email | Validation works | Missing email validation |
| should handle duplicate username | Uniqueness constraint | Race condition in user creation |

## Edge cases covered
- [ ] Empty input
- [ ] Invalid input
- [ ] Boundary values
- [ ] The original bug (if fixing one)

## Not tested (and why)
- Database connection (framework handles it)
- JSON serialization (standard library)
```

## Examples

Input: "Write tests for the user registration"
→ Reminder: What bugs would these catch? Test validation, duplicates, edge cases — not just "it works"

Input: "Fix the bug where users can register with empty passwords"
→ Reminder: First write a test that reproduces the bug (empty password is accepted), then fix it, then verify the test fails without the fix

Input: "Add tests to increase coverage to 80%"
→ Reminder: Coverage is a metric, not a goal. Write tests that catch bugs, not tests that increase numbers.
