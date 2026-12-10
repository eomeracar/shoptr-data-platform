# Documentation

Every document has a short ID so it can be referenced from tickets, PRs and other documents.

| ID | Document | Path |
|---|---|---|
| WA | Working Agreement — how work is done | [working-agreement.md](working-agreement.md) |
| PB | Project Brief — what is being built and why | [project-brief.md](project-brief.md) |
| RM | Roadmap — sprint plan | [roadmap.md](roadmap.md) |
| AN | Analysis — one per sprint (`AN-S01`, `AN-S02`, …) | `analysis/` |
| DD | Data Dictionary — Olist source tables, keys and data issues | [data_dictionary.md](data_dictionary.md) |
| DL | Decision Log — dated technical decisions (`DL-001`, …) | [decision-log.md](decision-log.md) |
| PERF | Performance reports (`PERF-001`, …) | `performance/` |

## Numbering
- Sections: document ID + number, e.g. `WA-02` (Git Workflow); sub-items `WA-02.1` if needed.
- Records: sequence numbers, e.g. `DL-001`, `PERF-003`.
- Sprints: `S01`–`S12`.
- Azure Boards work item numbers (`#123`) are separate from document IDs.

## Open questions
Unresolved questions live in the document they belong to, under a heading that contains "Open questions" (e.g. `## Open questions`, or `## 6. Risks and open questions` in AN documents):
- Open: `- [ ] How long is a sprint?`
- Answered: `- [x] How long is a sprint? → 1 week (2026-12-07)`; significant answers also go to DL.

`tools/open_questions.py` collects every open item. Run it with `python tools/open_questions.py`.
Claude Code hooks in `.claude/settings.json` use it to surface the list at session start, plus a short reminder at most once a day.
