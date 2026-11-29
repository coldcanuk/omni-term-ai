#!/usr/bin/env python3
"""Check docs/toc.jsonl against the docs tree.

A plan file is listed. This script does not compare it to the code.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# kind -> directory under docs/
KINDS = {
    "knowledge": "knowledge",
    "research": "research",
    "plan": "plan",
    "graph": "graph",
    "runbook": "runbooks",
    "archived": "archived",
    "report": "reports",
}

GITLAB_README = "To make it easy for you to get started with GitLab"


def check(root: Path) -> list[str]:
    errors = []
    docs = root / "docs"
    for directory in KINDS.values():
        if not (docs / directory).is_dir():
            errors.append(f"missing docs/{directory}")
    readme = root / "README.md"
    text = readme.read_text(encoding="utf-8") if readme.is_file() else ""
    if not text.strip():
        errors.append("README.md is empty")
    if GITLAB_README in text:
        errors.append("README.md is still the GitLab template")
    toc_path = docs / "toc.jsonl"
    rows = []
    if not toc_path.is_file():
        errors.append("missing docs/toc.jsonl")
    else:
        for number, line in enumerate(toc_path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                errors.append(f"toc.jsonl line {number} is not JSON")
                continue
            if not isinstance(row, dict):
                errors.append(f"toc.jsonl line {number} is not an object")
                continue
            rows.append(row)
            kind = row.get("kind")
            if kind not in KINDS:
                errors.append(f"toc.jsonl line {number} has kind {kind!r}")
                continue
            path = row.get("path")
            prefix = f"docs/{KINDS[kind]}/"
            if not isinstance(path, str) or not path.startswith(prefix):
                errors.append(f"toc.jsonl line {number} path {path!r} is not under {prefix}")
                continue
            if not (root / path).is_file():
                errors.append(f"toc.jsonl lists {path} but that file is missing")
    listed = {row.get("path") for row in rows}
    if docs.is_dir():
        for path in docs.rglob("*"):
            if not path.is_file() or path.name == "toc.jsonl":
                continue
            rel = path.relative_to(root).as_posix()
            if rel not in listed:
                errors.append(f"toc.jsonl does not list {rel}")
    return errors


def main() -> int:
    errors = check(ROOT)
    for message in errors:
        print("docs check:", message, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
