# Web tasks, 14 December 2026: five ways, three runs

The six tasks of `tasks-web.json`, each done three times by Claude Code alone and by Claude Code with
Playwright MCP, Orca, Aside and Hata: 90 sessions, all of them kept in `sessions/`. The table is in
[REPORT.md](REPORT.md), made from `rows.json` by `report.py` of this repository; every session is linked
from [SESSIONS.md](SESSIONS.md).

| Way | Done | Cost against alone (95%) | Time against alone (95%) |
|---|---|---|---|
| with Playwright MCP | 18 of 18 | +9% (+3% … +17%) | −22% (−32% … −10%) |
| with Orca | 18 of 18 | +7% (−0% … +16%) | +12% (−8% … +36%) |
| with Aside | 18 of 18 | +3% (−4% … +12%) | −5% (−19% … +10%) |
| with Hata | 18 of 18 | −20% (−25% … −15%) | −47% (−54% … −40%) |

Claude Code alone did all 18 in $0.71 and 191 s (the sum over the tasks of each task's average).

## What was run

- Model `claude-sonnet-5-5` in Claude Code 2.1.346, `--permission-mode acceptEdits`, on one Mac
  (Apple M2 Pro, macOS 27.0.1). Sessions one after another, the order of the ways turned with every run,
  the prompt cache warmed before every session the same way for all.
- Playwright MCP 0.0.87 (headless, isolated), Orca 1.4.308, Aside 2.26.1210.2014 through its `repl` tool
  only (its `exec` hands the task to Aside's own agent, whose work cannot be seen or priced).
- Hata built from commit `3593b7b` with nothing uncommitted; the checksum of the binary is in
  `manifest.json`.

## What to know about this run

- It was made with the runner as it stood before this repository was split from Hata's: the same sessions,
  the same checks and the same prices; only the paths and some fields of the manifest differ (the manifest
  has `hata_commit` and no `bench_commit`).
- The run was stopped twice for a few minutes while Hata was being built on the same Mac, so that the build
  would not slow the sessions. The sessions cut short then were thrown away and run again; every session
  kept here ran from start to end.
- The home folder and the account name are replaced in everything kept, and `publish.py` took out the ids
  of the Anthropic account the sessions ran under and, in one session that listed `/Applications` while
  looking for a browser, that list.
