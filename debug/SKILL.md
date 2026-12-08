---
name: debug
description: Systematic debugging — reproduce, isolate, fix, verify
tier: work
domain: coding
actions: [analyze, fix]
scope: task
tags: [troubleshooting, root-cause]
---

# Debug

A reminder to debug systematically, not randomly. The goal is to find the root cause, not to make the symptom go away.

## When to use

- Something is broken and you don't know why
- A test fails intermittently
- Production behaves differently from local
- You keep "fixing" the same bug

## The reminder

Before you start changing code, pause and ask:

**"Do I understand why this is broken, or am I just trying things?"**

If you're just trying things, stop. Random changes create new bugs and hide the original one.

## Systematic steps

### 1. Reproduce reliably

Can you make it fail on demand? If not, you don't understand it yet.

- Write down the exact steps
- Note what's different when it works vs when it fails
- If it's intermittent, find the trigger (timing, load, specific input)

### 2. Isolate the failure

Narrow it down to the smallest possible case:

- Binary search: comment out half the code, see if it still fails
- Minimal reproduction: delete everything not needed to trigger the bug
- If it's a regression: `git bisect` to find the commit that broke it

### 3. Form a hypothesis

Before you look at the fix, write down:

> "I think the bug is in `<location>` because `<reason>`."

If you can't form a hypothesis, you haven't isolated enough. Go back to step 2.

### 4. Test the hypothesis

Change ONE thing. See if it fixes the reproduction case.

- If it fixes: you found the root cause
- If it doesn't: your hypothesis was wrong. Form a new one.

### 5. Verify the fix

The fix must:
- Pass the original reproduction case
- Not break anything else (run the full test suite)
- Actually address the root cause, not just the symptom

Ask: **"If I revert this fix, does the bug come back?"** If not, you didn't fix the root cause.

## Common pitfalls

- **Fixing the symptom**: The null check stops the crash, but why was it null?
- **Adding logging everywhere**: Log strategically at boundaries, not randomly
- **Changing multiple things at once**: You'll never know which change fixed it
- **Assuming it's not your code**: It usually is. Check your recent changes first.

## Output format

```
# Debug: <what's broken>

## Reproduction
<exact steps to trigger the failure>

## Isolation
<smallest case that still fails>

## Hypothesis
I think the bug is in <location> because <reason>.

## Fix
<what changed>

## Verification
- [ ] Original case passes
- [ ] Full test suite passes
- [ ] Reverting the fix brings back the bug
```

## Examples

Input: "The API returns 500 sometimes"
→ Reminder: Can you reproduce it? What's different when it works?

Input: "This test passes locally but fails in CI"
→ Reminder: Isolate the difference — environment, timing, test order?

Input: "I fixed it by adding a null check"
→ Reminder: Why was it null? Is that the root cause or the symptom?
