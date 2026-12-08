#!/usr/bin/env python3
"""Validate catalog.json against GOVERNANCE.md rules.

Run before committing:

    python3 scripts/validate-catalog.py

Checks (fail = exit 1):
  - every skill has domain (exactly 1, from controlled vocab),
    actions (1-2, controlled vocab), and scope (exactly 1, controlled vocab)
  - (domain, actions, scope) triples are unique across skills — this is the
    mechanical coexistence check from GOVERNANCE.md section 2
  - free tags: <=3, lowercase-hyphen, no known synonyms
  - skill files exist and sha256 matches disk
  - every skill has >=3 triggers
  - no two skills share >50% of their triggers (overlap = boundary problem)
"""
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog.json"

DOMAINS = {"coding", "review", "docs", "ops", "data", "general"}
ACTIONS = {"write", "analyze", "fix", "search", "transform"}
SCOPES = {"task", "file", "diff", "repo"}
TAG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# known synonym groups: within a group, only the first is allowed
TAG_SYNONYMS = [
    ["performance", "perf"],
    ["security", "sec"],
    ["tech-debt", "debt-tracking"],
]

errors = []
warnings = []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def trigger_overlap(a: list, b: list) -> float:
    """Share of the smaller trigger set that also appears in the other."""
    sa, sb = set(t.lower() for t in a), set(t.lower() for t in b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / min(len(sa), len(sb))


def main() -> int:
    catalog = json.loads(CATALOG.read_text())
    skills = catalog["skills"]
    names = [s["name"] for s in skills]

    if len(names) != len(set(names)):
        err("duplicate skill names in catalog")

    for s in skills:
        name = s.get("name", "?")

        # domain
        domain = s.get("domain")
        if domain not in DOMAINS:
            err(f"{name}: domain must be exactly one of {sorted(DOMAINS)}, got {domain!r}")

        # actions
        actions = s.get("actions", [])
        if not (1 <= len(actions) <= 2) or not set(actions) <= ACTIONS:
            err(f"{name}: actions must be 1-2 of {sorted(ACTIONS)}, got {actions!r}")

        # scope
        scope = s.get("scope")
        if scope not in SCOPES:
            err(f"{name}: scope must be exactly one of {sorted(SCOPES)}, got {scope!r}")

        # free tags
        tags = s.get("tags", [])
        if len(tags) > 3:
            err(f"{name}: at most 3 free tags, got {len(tags)}")
        for t in tags:
            if not TAG_RE.match(t):
                err(f"{name}: tag {t!r} must be lowercase-hyphen")
            for group in TAG_SYNONYMS:
                if t in group[1:]:
                    err(f"{name}: tag {t!r} is a synonym of {group[0]!r}, use {group[0]!r}")

        # triggers
        if len(s.get("triggers", [])) < 3:
            err(f"{name}: at least 3 triggers required")

        # file + hash
        path = ROOT / s.get("path", "")
        if not path.is_file():
            err(f"{name}: file missing: {s.get('path')}")
        else:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if s.get("sha256") != digest:
                err(f"{name}: sha256 stale, run scripts/update-catalog-hashes.py")

    # triple uniqueness: (domain, frozenset(actions), scope) must be unique.
    # This is the mechanical coexistence check — GOVERNANCE.md section 2.
    triples = {}
    for s in skills:
        triple = (s.get("domain"), frozenset(s.get("actions", [])), s.get("scope"))
        if triple in triples:
            err(
                f"triple conflict: {triples[triple]['name']} and {s['name']} both occupy "
                f"(domain={triple[0]}, actions={sorted(triple[1])}, scope={triple[2]}). "
                f"Per GOVERNANCE.md, only one skill per (domain, actions, scope) triple. "
                f"Merge them or differentiate the scope."
            )
        else:
            triples[triple] = s

    # trigger overlap: >50% shared triggers between any two skills = boundary problem
    for i, a in enumerate(skills):
        for b in skills[i + 1:]:
            overlap = trigger_overlap(a.get("triggers", []), b.get("triggers", []))
            if overlap > 0.5:
                warn(
                    f"{a['name']} vs {b['name']}: {overlap:.0%} trigger overlap "
                    f"— clarify the boundary in both descriptions"
                )

    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"FAIL: {e}", file=sys.stderr)
    if errors:
        print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)", file=sys.stderr)
        return 1
    print(f"ok: {len(skills)} skills, {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
