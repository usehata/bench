# Office tasks, 14 December 2026: Claude Code alone and with Hata, three runs

The ten tasks of `tasks-office.json` (Excel, Word and PowerPoint files edited and made, archives, PDFs, a
table made from a web page), each done three times by Claude Code alone and with Hata: 60 sessions, all of
them kept in `sessions/` and linked from [SESSIONS.md](SESSIONS.md). The tables are in
[REPORT.md](REPORT.md), made from `rows.json` by `report.py` of this repository.

| Way | Done | Cost | Time |
|---|---|---|---|
| Claude Code alone | 24 of 30 | $1.22 | 336 s |
| with Hata | 30 of 30 | −28% (−33% … −21%) | −60% (−73% … −41%) |

How firm: the cost is lower with Hata in 7 of the 10 tasks, a difference that shuffling the sessions
gives by chance 3 times in 1000 (p = 0.003), and it stays between −21% and −31% with any one task left
out. The time is shorter in 8 of the 10 tasks and stays between −47% and −63% without any one task, but
its p is 0.105: one session of Claude Code alone took 278 s on `office-pictures` where the others took a
few dozen seconds, and in a test that shuffles sessions such a session weighs a lot. Read the time as
clearly shorter in most tasks, not as a figure as firm as the cost.

Claude Code alone did not finish 6 of its 30 sessions; Hata finished all 30. What the check said:

- `office-orders`, run 1: a row of totals was added at the end of the table that was asked for.
- `office-sales`, run 2: the summary held a number in place of a formula, and a wrong one.
- `office-delivery`, runs 2 and 3: the archive made again held the hidden `._` files macOS adds.
- `office-printing`, runs 2 and 3: the PDF of the workbook had its text as a picture, not as text.

## What was run

- Model `claude-sonnet-5-5` in Claude Code 2.1.346, `--permission-mode acceptEdits`, on one Mac
  (Apple M2 Pro, macOS 27.0.1). Sessions one after another, nothing else running on the bench's folder,
  the order of the ways turned with every run, the prompt cache warmed before every session alike.
- Both ways had the same skills, Anthropic's own skills for Word, Excel, PowerPoint and PDF among them:
  Claude Code alone called them 28 times, the sessions with Hata twice.
- Hata, the build of 14 December 2026 (its checksum is in `manifest.json`), the same build as the web run
  of the same day.

## What to know about this run

- It was made with the runner as it stood before this repository was split from Hata's: the same sessions,
  checks and prices; only paths and some fields of the manifest differ.
- An earlier attempt the same afternoon was stopped after a few sessions: another run had been started on
  the same folder and the two spoilt each other's sessions. Its results were thrown away; this run was
  made from the start with nothing beside it.
- The home folder and the account name are replaced in everything kept, and `publish.py` took out the ids
  of the Anthropic account the sessions ran under.
