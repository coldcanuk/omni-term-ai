#!/usr/bin/env python3
"""Tests for scripts/check-docs.py."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_checker():
    path = Path(__file__).resolve().with_name("check-docs.py")
    spec = importlib.util.spec_from_file_location("check_docs", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check_docs = load_checker()


def write_tree(root: Path, toc_lines, extra=None):
    for directory in ("knowledge", "research", "plan", "graph", "runbooks", "archived", "reports"):
        (root / "docs" / directory).mkdir(parents=True)
        readme = root / "docs" / directory / "README.md"
        if directory not in {"plan", "reports"}:
            readme.write_text("# holder\n", encoding="utf-8")
    (root / "docs" / "plan" / "note.md").write_text("# note\n", encoding="utf-8")
    (root / "docs" / "graph" / "one.mmd").write_text("flowchart LR\n", encoding="utf-8")
    (root / "README.md").write_text("# Omni Term AI\n", encoding="utf-8")
    if extra:
        extra(root)
    (root / "docs" / "toc.jsonl").write_text("\n".join(toc_lines) + "\n", encoding="utf-8")


class CheckDocsTest(unittest.TestCase):
    def test_repo_passes(self):
        self.assertEqual(check_docs.check(ROOT), [])

    def test_unknown_kind_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_tree(
                root,
                [
                    '{"kind": "repo", "name": "omni-term-ai"}',
                    '{"kind": "plan", "path": "docs/plan/note.md", "title": "n", "summary": "s"}',
                    '{"kind": "graph", "path": "docs/graph/one.mmd", "title": "g", "summary": "s"}',
                    '{"kind": "knowledge", "path": "docs/knowledge/README.md", "title": "k", "summary": "s"}',
                    '{"kind": "research", "path": "docs/research/README.md", "title": "r", "summary": "s"}',
                    '{"kind": "runbook", "path": "docs/runbooks/README.md", "title": "b", "summary": "s"}',
                    '{"kind": "archived", "path": "docs/archived/README.md", "title": "a", "summary": "s"}',
                ],
            )
            errors = check_docs.check(root)
            self.assertTrue(any("kind 'repo'" in error for error in errors), errors)

    def test_unlisted_file_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def add(path):
                (path / "docs" / "plan" / "extra.md").write_text("# extra\n", encoding="utf-8")

            write_tree(
                root,
                [
                    '{"kind": "plan", "path": "docs/plan/note.md", "title": "n", "summary": "s"}',
                    '{"kind": "graph", "path": "docs/graph/one.mmd", "title": "g", "summary": "s"}',
                    '{"kind": "knowledge", "path": "docs/knowledge/README.md", "title": "k", "summary": "s"}',
                    '{"kind": "research", "path": "docs/research/README.md", "title": "r", "summary": "s"}',
                    '{"kind": "runbook", "path": "docs/runbooks/README.md", "title": "b", "summary": "s"}',
                    '{"kind": "archived", "path": "docs/archived/README.md", "title": "a", "summary": "s"}',
                ],
                extra=add,
            )
            errors = check_docs.check(root)
            self.assertTrue(any("does not list docs/plan/extra.md" in error for error in errors), errors)

    def test_gitlab_readme_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_tree(
                root,
                [
                    '{"kind": "plan", "path": "docs/plan/note.md", "title": "n", "summary": "s"}',
                    '{"kind": "graph", "path": "docs/graph/one.mmd", "title": "g", "summary": "s"}',
                    '{"kind": "knowledge", "path": "docs/knowledge/README.md", "title": "k", "summary": "s"}',
                    '{"kind": "research", "path": "docs/research/README.md", "title": "r", "summary": "s"}',
                    '{"kind": "runbook", "path": "docs/runbooks/README.md", "title": "b", "summary": "s"}',
                    '{"kind": "archived", "path": "docs/archived/README.md", "title": "a", "summary": "s"}',
                ],
            )
            readme = root / "README.md"
            readme.write_text(
                readme.read_text(encoding="utf-8") + "\nTo make it easy for you to get started with GitLab\n",
                encoding="utf-8",
            )
            errors = check_docs.check(root)
            self.assertTrue(any("GitLab template" in error for error in errors), errors)

    def test_report_kind_accepts_a_listed_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def add(path):
                (path / "docs" / "reports" / "audit.md").write_text("# audit\n", encoding="utf-8")

            write_tree(
                root,
                [
                    '{"kind": "plan", "path": "docs/plan/note.md", "title": "n", "summary": "s"}',
                    '{"kind": "graph", "path": "docs/graph/one.mmd", "title": "g", "summary": "s"}',
                    '{"kind": "graph", "path": "docs/graph/README.md", "title": "g", "summary": "s"}',
                    '{"kind": "knowledge", "path": "docs/knowledge/README.md", "title": "k", "summary": "s"}',
                    '{"kind": "research", "path": "docs/research/README.md", "title": "r", "summary": "s"}',
                    '{"kind": "runbook", "path": "docs/runbooks/README.md", "title": "b", "summary": "s"}',
                    '{"kind": "archived", "path": "docs/archived/README.md", "title": "a", "summary": "s"}',
                    '{"kind": "report", "path": "docs/reports/audit.md", "title": "audit", "summary": "s"}',
                ],
                extra=add,
            )
            self.assertEqual(check_docs.check(root), [])

    def test_unlisted_report_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def add(path):
                (path / "docs" / "reports" / "audit.md").write_text("# audit\n", encoding="utf-8")

            write_tree(
                root,
                [
                    '{"kind": "plan", "path": "docs/plan/note.md", "title": "n", "summary": "s"}',
                    '{"kind": "graph", "path": "docs/graph/one.mmd", "title": "g", "summary": "s"}',
                    '{"kind": "knowledge", "path": "docs/knowledge/README.md", "title": "k", "summary": "s"}',
                    '{"kind": "research", "path": "docs/research/README.md", "title": "r", "summary": "s"}',
                    '{"kind": "runbook", "path": "docs/runbooks/README.md", "title": "b", "summary": "s"}',
                    '{"kind": "archived", "path": "docs/archived/README.md", "title": "a", "summary": "s"}',
                ],
                extra=add,
            )
            errors = check_docs.check(root)
            self.assertTrue(any("does not list docs/reports/audit.md" in error for error in errors), errors)

    def test_ci_checks_docs(self):
        text = (ROOT / ".github/workflows/packages.yml").read_text(encoding="utf-8")
        self.assertIn("python3 scripts/check-docs.py", text)
        json.loads((ROOT / "docs" / "toc.jsonl").read_text(encoding="utf-8").splitlines()[0])


if __name__ == "__main__":
    unittest.main()
