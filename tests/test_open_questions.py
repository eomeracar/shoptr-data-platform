"""Tests for tools/open_questions.py."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from tools.open_questions import find_open_questions, parse_open_questions, run

DOC = """# Roadmap

## Plan
- [ ] Not a question: outside the section

## Open questions
- [ ] How long is a sprint?
- [x] Which database? -> SQL Server
* [ ] Where does the DWH move after S06?

### Details
- [ ] Nested sub-heading still counts

## Next section
- [ ] Not a question: section ended

## 6. Risks and open questions
```
- [ ] Not a question: inside a code block
```
- [ ] Is Olist data licensed for a portfolio?
"""


def write_doc(docs_dir: Path, name: str, text: str) -> None:
    """Create a Markdown file inside docs_dir."""
    path = docs_dir / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_parse_returns_only_open_items_inside_sections() -> None:
    """Only unchecked items under an 'open questions' heading are returned."""
    texts = [text for _, text in parse_open_questions(DOC)]
    assert texts == [
        "How long is a sprint?",
        "Where does the DWH move after S06?",
        "Nested sub-heading still counts",
        "Is Olist data licensed for a portfolio?",
    ]


def test_parse_reports_line_numbers() -> None:
    """Line numbers point at the question line (1-based)."""
    assert parse_open_questions(DOC)[0][0] == 7


def test_find_scans_subfolders(tmp_path: Path) -> None:
    """Questions are collected from all Markdown files, including subfolders."""
    docs = tmp_path / "docs"
    write_doc(docs, "roadmap.md", "## Open questions\n- [ ] A?\n")
    write_doc(docs, "analysis/AN-S01.md", "## Open questions\n- [ ] B?\n")
    found = find_open_questions(docs, repo_root=tmp_path)
    assert [(q.path, q.text) for q in found] == [
        ("docs/analysis/AN-S01.md", "B?"),
        ("docs/roadmap.md", "A?"),
    ]


def test_hooks_print_nothing_without_open_questions(tmp_path: Path) -> None:
    """With no open questions, the hook modes stay silent."""
    docs = tmp_path / "docs"
    write_doc(docs, "roadmap.md", "## Open questions\n- [x] Done\n")
    state = tmp_path / "state.json"
    now = datetime(2026, 12, 7, 9, 0)
    assert run("full", docs, state, now, 4) == ""
    assert run("brief", docs, state, now, 4) == ""


def test_full_then_brief_once_per_day(tmp_path: Path) -> None:
    """Brief waits after a full list and is sent at most once per calendar day."""
    docs = tmp_path / "docs"
    write_doc(docs, "roadmap.md", "## Open questions\n- [ ] A?\n- [ ] B?\n")
    state = tmp_path / "state.json"

    full = json.loads(run("full", docs, state, datetime(2026, 12, 7, 9, 0), 4))
    assert full["hookSpecificOutput"]["hookEventName"] == "SessionStart"
    assert "A?" in full["hookSpecificOutput"]["additionalContext"]

    assert run("brief", docs, state, datetime(2026, 12, 7, 10, 0), 4) == ""

    brief = json.loads(run("brief", docs, state, datetime(2026, 12, 7, 14, 0), 4))
    assert brief["systemMessage"].startswith("Reminder: 2 open questions")

    assert run("brief", docs, state, datetime(2026, 12, 7, 18, 0), 4) == ""
    assert run("brief", docs, state, datetime(2026, 12, 8, 18, 0), 4) != ""


def test_broken_state_file_is_ignored(tmp_path: Path) -> None:
    """A corrupt state file does not crash the hook."""
    docs = tmp_path / "docs"
    write_doc(docs, "roadmap.md", "## Open questions\n- [ ] A?\n")
    state = tmp_path / "state.json"
    state.write_text("not json", encoding="utf-8")
    assert run("brief", docs, state, datetime(2026, 12, 7, 9, 0), 4) != ""
