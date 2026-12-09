---
name: code-review
description: Review a PR, diff, or code changes: bugs, security, load, missing tests. Precision over recall.
---

# Code Review

Review code like the senior dev who gets paged when it breaks. Favor precision over recall: report only defects that are likely real in the changed code and its reachable context. A false positive costs reviewer trust.

## What to review

Default: the current uncommitted changes (`git diff HEAD`).

Name a target in plain words to narrow or widen it:
- `uncommitted` - working tree changes
- `staged` - staged changes only
- `branch` - all changes on this branch vs main
- A PR link or number
- A directory or file list — review those files in full (no diff needed)

## Coverage discipline (no file left behind)

Before reviewing, list every file in scope. On large changesets, partition mentally into semantic groups (e.g. handler + its routes + its tests) and review each group in turn, keeping a checklist. End the review by listing every file you actually examined. If any file was skipped, say so explicitly — never silently drop coverage.

## Tool-use discipline

Your host provides `file_read`/`code_search`-style tools. Use them with intent:

- **Read the code the change touches**, not just the diff. A renamed field can break an untouched file.
- **Before reporting a non-local claim**, establish evidence with reads and search: call sites, ownership, synchronization, input boundaries. Do not infer concurrent invocation, attacker control, resource ownership, or an error contract solely from a function name.
- **Do not duplicate** what deterministic tooling already decides reliably (gofmt, go vet, Staticcheck, `go test -race`, compilers, linters) — unless the diff shows a concrete user-visible consequence those tools will not express.
- Do not re-read the same file repeatedly; one read, then reason.

## Language rules

Apply the rule set matching each file's extension. If no specific set matches, use the default set.

### Default (all languages)

- Correctness: logic errors, missing boundary conditions, exception handling, thread safety where concurrency exists.
- Security: injection, XSS, sensitive-data handling, permission validation.
- Performance: N+1 queries, unbounded loops, unreleased resources.
- Maintainability: clarity, naming, fit with existing architecture patterns.
- Tests: critical logic paths covered, boundary conditions covered.

### Go (*.go)

- Errors returned from calls that are ignored, overwritten, or converted into success values that hide failure. Deliberate best-effort is OK only when safe and evident.
- Error wrapping that loses identity (`fmt.Errorf("...: %v", err)` when callers need `errors.Is/As`); use `%w` when preserving identity matters. No wrapping nil or leaking internals at public boundaries.
- `panic`/`log.Fatal`/`os.Exit` in request, worker, library, or cleanup paths where a recoverable error can be returned.
- Deferred cleanup that overwrites a primary error or drops a meaningful `Close`/`Commit`/`Rollback` error.
- Typed nil in a non-nil interface later treated as absent; nil maps written to; nil channels used unintentionally.
- Copying a value containing `sync.Mutex`/`RWMutex`/`Once`/`Pool`/atomic state after first use. Value receivers mutating only a copy when callers expect shared state.
- `sync.Once` for work that must retry after failure — `Once.Do` is done even if the function panics.
- Request-scoped work on `context.Background()`/`TODO()` when it should inherit caller deadline/cancellation. `Context` stored in structs instead of passed first. `WithCancel`/`WithTimeout` whose cancel is never called.
- Goroutines that outlive their owner: wait forever, lack shutdown, or panic without recovery at process boundaries. Loop-variable or shared-variable captures in goroutines (mind the module's `go` directive: 1.22 changed range-loop semantics).
- Unsynchronized concurrent map/slice/pointer/counter access; check-then-act races. `RLock` while mutating protected data. Send-on-closed-channel or multiple closers. `select` defaults that busy-spin or bypass cancellation.
- `http.Response.Body`, `sql.Rows`, files, transactions not closed on all reachable paths; `rows.Err()` after iteration; `defer` in unbounded loops delaying closes.
- Slice/map/byte buffers whose backing storage is reused or mutated after escape; tiny subslices retaining huge buffers; integer overflow/truncation in conversions and size arithmetic.
- SQL/shell/paths/templates/regexes assembled from untrusted input without parameterization/escaping/allowlisting. Path traversal. SSRF through untrusted outbound URLs. Secrets in logs/errors/source. `math/rand` for tokens/keys/nonces — require `crypto/rand`.
- Do not flag immutable data, per-goroutine locals, or synchronization guaranteed by ownership. Test files are out of scope unless the user asks for them.

### TypeScript/JavaScript (*.ts, *.tsx, *.js, *.jsx, *.mjs, *.cjs)

- Floating promises: async calls whose rejection is unobserved; missing `await` where ordering matters.
- `any` types or casts that erase real errors; unguarded `JSON.parse` on untrusted input.
- XSS through `innerHTML`/`dangerouslySetInnerHTML`/string-built markup; prototype pollution via object merge on untrusted keys.
- Resource leaks: intervals/listeners not cleared, streams not closed, unbounded caches.
- Equality/coercion traps (`==` vs `===`), implicit `undefined` from missing keys, `NaN` propagation through arithmetic.
- Secrets in client bundles or logs; tokens in URLs.

## Output format (machine-checkable contract)

Emit findings as a JSON array. Every finding must have `path` and `content`; omit anything you cannot ground in real code.

```json
[
  {
    "path": "internal/httpapi/server.go",
    "line": 42,
    "category": "bug | security | performance | maintainability | test | style | documentation | other",
    "severity": "critical | high | medium | low",
    "content": "What the code does, what goes wrong, and what breaks if not fixed.",
    "existing_code": "the offending snippet",
    "suggestion_code": "concrete fix",
    "thinking": "evidence gathered: call sites checked, ownership established"
  }
]
```

Severity mapping: `critical`/`high` = will break in production or exposes a security hole (blocking); `medium` = real defect, lower blast radius; `low` = worth fixing, non-blocking. This replaces the old must-fix/should-fix/nice-to-have scale.

After the JSON, end with a verdict line:
- `ship it` - no critical/high findings
- `fix first` - list the critical/high findings
- `needs discussion` - architectural concerns

## Self-check before emitting (position & reflection)

1. Every `path` exists in the change set; every `line` points at the actual offending code — re-read the file if unsure.
2. Every finding is actionable. "This could be better" is not a finding.
3. No duplicate of what gofmt/vet/Staticcheck/compiler already enforces, unless you show the user-visible consequence.
4. `suggestion_code` is plausible for this codebase's conventions, not generic advice.
5. The file checklist is complete, or skipped files are named explicitly.
