# WA — Working Agreement

How work is done in this project: tickets, Git, AI-assisted development, bugs, performance and analysis.
Other documents: see [docs/README.md](README.md).

| Section | Topic |
|---|---|
| WA-01 | Ticket Standard |
| WA-02 | Git Workflow |
| WA-03 | AI-Assisted Development |
| WA-04 | Bug and Scenario Policy |
| WA-05 | Performance Work |
| WA-06 | Analysis Process |

---

## WA-01 · Ticket Standard

### Hierarchy (Azure Boards, Agile process)
- **Epic** = month · **Feature** = sprint · **User Story** = day · **Task** = one unit of work (1–2 hours)

### Task template
Every project task uses this structure in its description:

```
Goal:        Why this task exists, in one sentence.
Steps:       Numbered, concrete actions.
Acceptance:  - [ ] Testable checks; each one is clearly true or false.
Output:      PR link, file, doc page or screenshot.
AI mode:     Tutor | Pair | Agent | No-AI
Resources:   (optional) docs, roadmap.sh topics or videos to use
```

### AI modes
- **Tutor:** AI explains and quizzes; I write all the code. Used when learning something new.
- **Pair:** I write; AI reviews and suggests.
- **Agent:** Claude Code writes; I review every line, test and measure.
- **No-AI:** No AI at all.

### Writing rules
- One task = one clear outcome. If it needs "and" twice, split it.
- Acceptance criteria must be checkable without opinion: "tests pass", not "code is clean".
- Learning and routine tasks need no template.
- Tasks reference the documents they follow, e.g. "Follows WA-02. Write results as PERF-002."

### Bug and scenario tickets
Extra fields: **Type** (A / B, see WA-04) · **How to trigger** (B only) · **Expected vs actual** · **Root cause** · **Fix** · **Regression test**.

### Definition of Done
- [ ] Work merged to `master` through a PR
- [ ] All tests pass, locally and in CI once it exists *(if applicable)*
- [ ] Acceptance criteria checked
- [ ] Docs/README updated if behavior changed *(if applicable)*
- [ ] PR notes what AI wrote and what I corrected *(not for exercise PRs)*
- [ ] Board updated

---

## WA-02 · Git Workflow

### Branches
- `master` is the default branch and is protected on GitHub: no direct pushes; changes only through pull requests.
- One branch per task, named `<type>/S<sprint>-<short-name>`:
  - `feature/S01-load-oltp`: new functionality
  - `fix/S01-reviews-duplicate-pk`: bug or scenario fix (result was wrong)
  - `docs/S01-data-dictionary`: documentation only
  - `perf/S04-revenue-report`: performance work (result unchanged, faster); paired with a PERF report
- Branches are deleted after merge.

### Commits
- Small and focused; one logical change per commit.
- Format: `<type>: <what changed>` ([Conventional Commits](https://www.conventionalcommits.org/)).
  - `feat: add incremental load for orders`
  - `fix: deduplicate order_reviews`
  - `perf: add covering index for daily revenue view`
  - `docs: add data dictionary`
  - Other types when needed: `test`, `refactor`, `chore`, `ci`.

### Pull requests
Every PR uses `.github/pull_request_template.md`:
- **What:** what changed and why
- **How tested:** commands run, results
- **AI notes:** what AI wrote, what I corrected

Exercise PRs (only files under `exercises/` and their tests) need no description; a clear title is enough.

Merge method: **squash and merge**.

### Self-review checklist (before every merge)
- [ ] I read every changed line, including AI-written code
- [ ] No secrets, passwords or personal data in the diff
- [ ] No `SELECT *` or row-by-row logic where a set-based approach works
- [ ] Tests added or updated for changed behavior
- [ ] Names are clear; no leftover debug code
- [ ] PR description is complete *(not for exercise PRs)*

---

## WA-03 · AI-Assisted Development

### Workflow (every project task)
1. **Understand:** for new concepts, have AI explain and quiz me (*Tutor* mode).
2. **Define:** write the acceptance criteria first, then give the agent a clear, scoped instruction.
3. **Generate:** Claude Code writes the code (*Agent* mode).
4. **Review and verify:** read every changed line, run the tests, measure performance; check the execution plan for SQL changes.
5. **Record:** list in the PR's *AI notes* what AI wrote and what I corrected.

### Rules
- **Never merge code I don't understand.** If I can't explain a line, I ask AI to explain it or rewrite it myself.
- **AI-written code must have tests.** No merge without at least one test covering the new behavior.
- **Keep AI changes small.** One task, one focused change; large changes are split into several steps and PRs.
- `CLAUDE.md` holds the project rules for the agent and points to this document.

### Decisions
- **Proportional to impact:** hard-to-reverse or cross-cutting choices go through an AN options table or a DL entry; local, easily changed choices get a one-line rationale in the code or PR.
- **Design before code:** for non-trivial tasks, agree on structure and interfaces before generating code.
- **Material decisions must be explainable:** for every hard-to-reverse or cross-cutting choice, I understand the rationale, trade-offs and implications well enough to explain and defend them in a review or interview.
- **Challenges are evaluated on their merits** before a decision is kept or changed.

### Security
- Never share passwords, API keys, `.env` contents or personal data with AI tools.
- Never share data or code from previous employers.

---

## WA-04 · Bug and Scenario Policy

### Types
- **Type A – Real issue:** a problem that genuinely exists in the data or environment (e.g. duplicate reviews in Olist, port 1433 already in use). **Verified before the ticket is written:** the ticket includes the query or check that proves it.
- **Type B – Triggered scenario:** a failure caused on purpose to test resilience (e.g. kill the ETL mid-run, start the same DAG twice). **The ticket includes exact trigger steps.** Only failures that happen in real systems; no invented problems.
- **⚡ Urgent request:** an unplanned business request mid-sprint, brought by the business side.

### Rules
- Every sprint includes at least one Type A or Type B ticket.
- Bugs found during normal work are logged as Type A tickets.
- Urgent requests take priority: the lowest-priority planned task moves to the next sprint, and the retro notes what was pushed. *(Trial rule; reviewed at the Sprint 4 retro.)*

### Handling flow
1. **Reproduce:** make it happen reliably.
2. **Measure impact:** how many rows, which reports, how long.
3. **Find the root cause:** not just the symptom.
4. **Fix.**
5. **Add a regression test** so it cannot silently come back.
6. **Write it up** in the PR; if it is about performance, also as a PERF report (WA-05).

---

## WA-05 · Performance Work

### When
Planned performance tasks, and any time something is noticeably slow.

### PERF report format
Each report is `docs/performance/PERF-xxx.md`:
1. **Context:** which query or job, and why it matters (business impact).
2. **Baseline:** duration, logical reads, CPU. Tools: `SET STATISTICS IO, TIME`, Query Store; `EXPLAIN ANALYZE` on PostgreSQL.
3. **Plan analysis:** most expensive operators, estimated vs actual rows, warnings (spills, implicit conversions, key lookups).
4. **Root cause:** the real reason, not the symptom.
5. **Options and fix:** what was considered, what was chosen, and why.
6. **Verification:** the same measurement after the fix; side effects (write cost, impact on other queries).
7. **Lessons:** one or two sentences.

### Rules
- Measure before and after under the same conditions: same data volume; note whether the cache was warm or cold.
- One change at a time, so the effect of each change is clear.
- Before adding an index: check existing indexes and the write cost on the table.
- Save plans (`.sqlplan` files or screenshots) next to the report.
- Every report must be explainable in two minutes.

---

## WA-06 · Analysis Process

Before a sprint is planned, its work is analysed. Decisions are made in analysis; tickets come out of it.

### Flow
**AN** (analysis) → **DL** (significant decisions) → **tickets** (Azure Boards) → code → **PERF** / docs

### Roles
- **Business side and reviewer (Claude):** brings the business request, answers clarifying questions as the requester, challenges options, and writes the AN document.
- **Data engineer (me):** asks clarifying questions, evaluates options, **makes the decisions**, and approves the AN document.

### Session (Saturday, about 1–1.5 hours, for the next sprint)
1. **Request:** the business request is presented.
2. **Clarification:** I ask questions; answers come from the requester's point of view.
3. **Data:** source tables, data profile, known data issues; I run profiling queries if needed.
4. **Options:** alternatives with pros and cons; each option is challenged.
5. **Decision:** made by me, with reasons; significant ones also go to DL.
6. **Tasks:** resulting tickets are written to the WA-01 standard.

### AN document template (`docs/analysis/AN-Sxx.md`)
```
Status:            Draft | Approved
1. Business request
2. Requirements     functional / non-functional (time, volume, failure handling)
3. Data analysis    sources, profile, known issues
4. Options considered
5. Decision         chosen option and reasons (link DL entries)
6. Risks and open questions
7. Resulting tasks
```
No tickets are created until the AN document is **Approved**.
