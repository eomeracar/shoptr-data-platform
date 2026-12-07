"""Collect open questions from the project docs.

A question is open when it is an unchecked task item (``- [ ] ...``) inside a
Markdown section whose heading contains "open questions" (for example
``## Open questions`` or ``## 6. Risks and open questions``). Answering a
question means ticking it (``- [x] ...``) and writing the answer next to it.

Modes:
    list   Print all open questions as plain text (default, for humans).
    full   Claude Code SessionStart hook: emit the full list as hook JSON.
    brief  Claude Code UserPromptSubmit hook: emit a short reminder at most
           once per calendar day, and only some hours after the last full list.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOCS_DIR = REPO_ROOT / "docs"
DEFAULT_STATE_FILE = REPO_ROOT / ".claude" / "state" / "open_questions.json"
DEFAULT_BRIEF_DELAY_HOURS = 4.0

SECTION_KEYWORD = "open questions"
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
OPEN_ITEM_RE = re.compile(r"^\s*[-*]\s+\[ \]\s+(.+?)\s*$")
FENCE_PREFIX = "```"


@dataclass(frozen=True)
class OpenQuestion:
    """One unanswered question found in a document."""

    path: str
    line: int
    text: str


def parse_open_questions(text: str) -> list[tuple[int, str]]:
    """Return (line number, question) pairs for open items in "open questions" sections."""
    results: list[tuple[int, str]] = []
    section_level: int | None = None
    in_fence = False
    for number, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith(FENCE_PREFIX):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        heading = HEADING_RE.match(line)
        if heading:
            level = len(heading.group(1))
            if section_level is not None and level <= section_level:
                section_level = None
            if section_level is None and SECTION_KEYWORD in heading.group(2).lower():
                section_level = level
            continue
        if section_level is None:
            continue
        item = OPEN_ITEM_RE.match(line)
        if item:
            results.append((number, item.group(1)))
    return results


def find_open_questions(
    docs_dir: Path, repo_root: Path = REPO_ROOT
) -> list[OpenQuestion]:
    """Scan every Markdown file under docs_dir and collect its open questions."""
    questions: list[OpenQuestion] = []
    for path in sorted(docs_dir.rglob("*.md")):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            logger.warning("Skipping %s: %s", path, exc)
            continue
        try:
            shown = path.relative_to(repo_root).as_posix()
        except ValueError:
            shown = path.as_posix()
        questions.extend(
            OpenQuestion(shown, line, q) for line, q in parse_open_questions(text)
        )
    return questions


def format_full(questions: list[OpenQuestion]) -> str:
    """Render the full list of open questions, one per line."""
    lines = [f"Open questions in the docs ({len(questions)}):"]
    lines.extend(f"- {q.path}:{q.line}: {q.text}" for q in questions)
    return "\n".join(lines)


def format_brief(questions: list[OpenQuestion]) -> str:
    """Render a one-line reminder with the number of open questions per file."""
    per_file = Counter(q.path for q in questions)
    files = ", ".join(f"{path} ({count})" for path, count in per_file.items())
    return (
        f"Reminder: {len(questions)} open questions are waiting for answers: {files}."
    )


def load_state(state_file: Path) -> dict[str, str]:
    """Read the reminder state; return an empty state if it is missing or broken."""
    try:
        data = json.loads(state_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def save_state(state_file: Path, state: dict[str, str]) -> None:
    """Write the reminder state, creating its folder if needed."""
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")


def should_send_brief(state: dict[str, str], now: datetime, delay_hours: float) -> bool:
    """Return True if no brief was sent today and the last full list is old enough."""
    if state.get("last_brief_date") == now.date().isoformat():
        return False
    last_full = state.get("last_full")
    if last_full:
        try:
            if now - datetime.fromisoformat(last_full) < timedelta(hours=delay_hours):
                return False
        except ValueError:
            pass
    return True


def hook_output(event: str, message: str) -> str:
    """Build the JSON a Claude Code hook prints: shown to the user and passed to the model."""
    context = (
        f"{message}\n"
        "Mention these open questions to the user in your reply, briefly, "
        "and offer to record their answers in the docs."
    )
    return json.dumps(
        {
            "systemMessage": message,
            "hookSpecificOutput": {
                "hookEventName": event,
                "additionalContext": context,
            },
        }
    )


def run(
    mode: str,
    docs_dir: Path,
    state_file: Path,
    now: datetime,
    delay_hours: float,
) -> str:
    """Return what should be printed for the given mode ('' means print nothing)."""
    questions = find_open_questions(docs_dir)
    if mode == "list":
        return format_full(questions) if questions else "No open questions."
    if not questions:
        return ""
    state = load_state(state_file)
    if mode == "full":
        state["last_full"] = now.isoformat(timespec="seconds")
        save_state(state_file, state)
        return hook_output("SessionStart", format_full(questions))
    if mode == "brief":
        if not should_send_brief(state, now, delay_hours):
            return ""
        state["last_brief_date"] = now.date().isoformat()
        save_state(state_file, state)
        return hook_output("UserPromptSubmit", format_brief(questions))
    raise ValueError(f"Unknown mode: {mode}")


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mode", choices=["list", "full", "brief"], default="list")
    parser.add_argument("--docs-dir", type=Path, default=DEFAULT_DOCS_DIR)
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
    state_file = Path(os.environ.get("OPEN_QUESTIONS_STATE_FILE", DEFAULT_STATE_FILE))
    delay_hours = float(
        os.environ.get("OPEN_QUESTIONS_BRIEF_DELAY_HOURS", DEFAULT_BRIEF_DELAY_HOURS)
    )

    output = run(args.mode, args.docs_dir, state_file, datetime.now(), delay_hours)
    if output:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(output + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
