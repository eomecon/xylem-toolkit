#!/usr/bin/env python3
"""Regenerate sha256 fields in catalog.json from the SKILL.md files on disk.

Run after editing any skill, before committing:

    python3 scripts/update-catalog-hashes.py
"""
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog.json"


def main() -> int:
    catalog = json.loads(CATALOG.read_text())
    changed = False
    for skill in catalog["skills"]:
        skill_file = ROOT / skill["path"]
        if not skill_file.is_file():
            print(f"MISSING: {skill['path']}", file=sys.stderr)
            return 1
        digest = hashlib.sha256(skill_file.read_bytes()).hexdigest()
        if skill.get("sha256") != digest:
            skill["sha256"] = digest
            changed = True
            print(f"updated {skill['name']}: {digest[:12]}")
    if changed:
        CATALOG.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n")
        print("catalog.json updated")
    else:
        print("catalog.json already up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
