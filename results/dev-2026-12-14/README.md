# Coding tasks on open projects, 14 December 2026: Claude Code alone and with Hata, three runs

The eight tasks of `tasks-dev.json`, on two open projects: Commander.js (the command-line parser for Node,
v15.1.0) and Jinja (the template engine for Python, 3.1.6). On each, a bug told only by what its user
sees, several bugs at once, a new feature checked by hidden tests, and a question about how the code
works. Each was done three times by Claude Code alone and with Hata: 48 sessions, all of them kept in
`sessions/` and linked from [SESSIONS.md](SESSIONS.md). The tables are in [REPORT.md](REPORT.md), made from
`rows.json` by `report.py` of this repository.

| Way | Done | Cost | Time | Requests |
|---|---|---|---|---|
| Claude Code alone | 24 of 24 | $0.72 | 168 s | 44 |
| with Hata | 24 of 24 | +0% (−5% … +6%) | −12% (−19% … −3%) | 40 |

How firm: the time is shorter with Hata in 7 of the 8 tasks, a difference that shuffling the sessions
gives by chance 41 times in 1000 (p = 0.041), and it stays between −10% and −14% with any one task left
out. The cost is the same: lower in 5 of the 8 tasks, between −1% and +1% without any one task, p = 0.99.

These are short tasks: Claude Code alone does each in 3 to 10 requests, for 5 to 17 cents.

| Task | Cost with Hata | Time with Hata | Requests |
|---|---|---|---|
| `dev-commander-ask` | +11% | −11% | 3.0 → 3.0 |
| `dev-commander-bugs` | +9% | 0% | 8.0 → 7.7 |
| `dev-commander-feature` | −3% | −14% | 9.7 → 10.0 |
| `dev-commander-suggest` | −2% | −9% | 3.7 → 3.7 |
| `dev-jinja-ask` | +6% | −17% | 3.3 → 3.0 |
| `dev-jinja-bugs` | −4% | −24% | 6.7 → 4.7 |
| `dev-jinja-feature` | −1% | −6% | 5.7 → 5.0 |
| `dev-jinja-truncate` | −8% | −19% | 4.0 → 3.0 |

## How the tasks were checked before the run

Every task with tests was checked both ways: the project as it is passes them, the project with the task's
bugs (or without the feature its hidden tests ask for) does not. Jinja's own tests do not notice the bug of
`dev-jinja-truncate` (the one test of it happens to give the same result either way), so that task has a
hidden test of the case its prompt tells. The hidden tests of `dev-commander-feature` were run against a
written implementation of `envPrefix`: it passes them and the whole suite of Commander (1440 tests).

## What was run

- Model `claude-sonnet-5-5` in Claude Code 2.1.346, `--permission-mode acceptEdits`, on one Mac
  (Apple M2 Pro, macOS 27.0.1). Sessions one after another, the order of the ways turned with every run,
  the prompt cache warmed before every session alike. Both ways had the same skills.
- Hata, the build of 14 December 2026.

## What to know about this run

- During the second run another run of a bench was started on the same Mac and used the same working
  folder for three minutes: it replaced the project in the middle of the sessions of that time (one of
  them says so in its answer). The ten sessions that ran in those minutes were thrown away and measured
  again after it; the run as published holds none of them.
- The home folder and the account name are replaced in everything kept, and `publish.py` took out the ids
  of the Anthropic account the sessions ran under.
