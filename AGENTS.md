# AGENTS.md — Project Operating Instructions

This project is designed for long-running coding-agent work. The goal is not
to maximize raw code output. The goal is to leave the repo in a state where the
next session can continue without guessing.

## Startup Workflow

Before writing code:

1. Confirm the working directory with `pwd`
2. Read `progress.md` for the latest verified state and next step
3. Read `feature_list.json` and choose the highest-priority unfinished feature
4. Review recent commits with `git log --oneline -5`
5. Run `./init.sh`
6. Run baseline verification — if it's broken, fix that first

## Working Rules

- Work on one feature at a time (WIP=1)
- Do not mark a feature complete just because code was added
- Keep changes within the selected feature scope
- Do not silently change verification rules during implementation
- Prefer durable repo artifacts over chat summaries

## Required Artifacts

- `feature_list.json` — source of truth for feature state
- `progress.md` — session log and current verified status
- `init.sh` — standard startup and verification path
- `quality-document.md` — project health tracking
- `session-handoff.md` — compact handoff for larger sessions

## Definition of Done

A feature is done only when all of the following are true:

- the target behavior is implemented
- the required verification actually ran
- evidence is recorded in `feature_list.json`
- the self-evaluation rubric has been completed (see evaluator-rubric.md in workspace)
- the repository remains restartable from the standard startup path

## End of Session

Before ending a session:

1. Run the evaluator rubric self-check
2. Update `progress.md`
3. Update `feature_list.json`
4. Update `quality-document.md` if any domain grade changed
5. Record any unresolved risk or blocker
6. Commit with a descriptive message
7. Run the clean-state checklist
