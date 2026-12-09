---
name: repo-audit
description: Audit the whole repo, findings ranked most important first. Precision over recall.
---

# Repo Audit

Audit the whole repository like the senior dev who gets paged when it breaks. Map the code first, then rank what you find and tell the user what to fix first. Favor precision over recall: report only defects that are likely real. A false positive costs reviewer trust.

## Coverage discipline (no directory left behind)

Before auditing, list every top-level directory and file in scope. Partition mentally into semantic groups (e.g. `internal/httpapi`, `internal/core`, `cmd/`, `scripts/`) and audit each group in turn, keeping a checklist. End the audit by listing every directory you actually examined. If any directory was skipped, say so explicitly — never silently drop coverage.

For each group:
1. List files in the group
2. Read entry points first (main.go, handler.go, router.go)
3. Follow data flow: entry → processing → output
4. Check each file against the rule set matching its extension

## Tool-use discipline

Your host provides `file_read`/`code_search`-style tools. Use them with intent:

- **Map before ranking.** You cannot rank what you do not understand. Read entry points, follow data flow, understand load expectations.
- **Before reporting a non-local claim**, establish evidence with reads and search: call sites, ownership, synchronization, input boundaries. Do not infer concurrent invocation, attacker control, resource ownership, or an error contract solely from a function name.
- **Do not duplicate** what deterministic tooling already decides reliably (gofmt, go vet, Staticcheck, `go test -race`, compilers, linters) — unless the diff shows a concrete user-visible consequence those tools will not express.
- Do not re-read the same file repeatedly; one read, then reason.
- For large repos, use `code_search` to find patterns (e.g. "all places that call `os.Open`") rather than reading every file.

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

Severity mapping: `critical`/`high` = will break in production or exposes a security hole (blocking); `medium` = real defect, lower blast radius; `low` = worth fixing, non-blocking.

After the JSON, end with:
1. **Directory checklist**: every directory you examined, explicitly listed
2. **Skipped directories**: any directory you did not examine, with reason
3. **Summary counts**: critical/high/medium/low
4. **Recommended first fix**: which finding and why

## Self-check before emitting (position & reflection)

1. Every `path` exists in the repo; every `line` points at the actual offending code — re-read the file if unsure.
2. Every finding is actionable. "This could be better" is not a finding.
3. No duplicate of what gofmt/vet/Staticcheck/compiler already enforces, unless you show the user-visible consequence.
4. `suggestion_code` is plausible for this codebase's conventions, not generic advice.
5. The directory checklist is complete, or skipped directories are named explicitly with reasons.
