#!/usr/bin/env python3
"""Validate catalog.json against GOVERNANCE.md rules.

Run before committing:

    python3 scripts/validate-catalog.py

Checks (fail = exit 1):
  - every skill has domain (exactly 1, from controlled vocab) and actions (1-2, controlled vocab)
  - free tags: <=3, lowercase-hyphen, no known synonyms
  - skill files exist and sha256 matches disk
  - every skill has >=3 triggers
  - duplicate detection: warn when two skills share domain AND any action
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

    # duplicate suspicion: same domain + shared action
    for i, a in enumerate(skills):
        for b in skills[i + 1:]:
            if a.get("domain") == b.get("domain") and set(a.get("actions", [])) & set(b.get("actions", [])):
                warn(f"{a['name']} vs {b['name']}: same domain ({a['domain']}) and shared action "
                     f"({set(a['actions']) & set(b['actions'])}) — verify this is not a duplicate "
                     f"(see GOVERNANCE.md section 2)")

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
