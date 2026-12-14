# Desk tasks, 14 December 2026: Claude Code alone and with Hata, three runs

The ten tasks of `tasks-desk.json` (everyday work with files and archives: a file changed inside an archive
inside an archive, a month of logs looked through, a project packed for a client, what can be saved from a
damaged archive, tables made from folders of documents, letters renamed by what they say, a clause found
among sixteen contracts, a price list carried into an offer and a deck), each done three times by Claude
Code alone and with Hata: 60 sessions, all of them kept in `sessions/` and linked from
[SESSIONS.md](SESSIONS.md). The tables are in [REPORT.md](REPORT.md), made from `rows.json` by `report.py`
of this repository.

| Way | Done | Cost | Time | Requests |
|---|---|---|---|---|
| Claude Code alone | 30 of 30 | $0.77 | 176 s | 49 |
| with Hata | 30 of 30 | −3% (−6% … 0%) | −46% (−60% … −30%) | 40 |

How firm: the time is shorter with Hata in 7 of the 10 tasks, a difference that shuffling the sessions
gives by chance 29 times in 1000 (p = 0.029), and it stays between −35% and −50% with any one task left
out. The cost is lower in 7 of the 10 tasks and stays between −6% and −1% without any one task, but its p
is 0.265: read it as the same cost, not as a saving.

These are the smallest tasks of the bench: Claude Code alone does each in 3 to 8 requests, for 6 to 10
cents. Hata costs the same on them, not less, because what it adds to every session (the names of its tools
and its briefing, some 8% of a session this small) is about what it saves; on longer work that part
weighs less.

| Task | Cost with Hata | Time with Hata |
|---|---|---|
| `desk-damaged` | +11% | +4% |
| `desk-epub` | −10% | −28% |
| `desk-find` | −14% | −63% |
| `desk-invoices` | −2% | −49% |
| `desk-logs` | +25% | −77% |
| `desk-nested` | −6% | −35% |
| `desk-pack` | +9% | +10% |
| `desk-release` | −13% | −54% |
| `desk-rename` | −3% | 0% |
| `desk-sync` | −16% | −52% |

## What was run

- Model `claude-sonnet-5-5` in Claude Code 2.1.346, `--permission-mode acceptEdits`, on one Mac
  (Apple M2 Pro, macOS 27.0.1). Sessions one after another, nothing else running on the bench's folder,
  the order of the ways turned with every run, the prompt cache warmed before every session alike.
- Both ways had the same skills.
- Hata, a later build of 14 December 2026 than the web and office runs (its checksum is in
  `manifest.json`).

## What to know about this run

- Hata was changed the same afternoon because of what earlier runs of these tasks showed: on the first
  build Hata cost 12% more than Claude Code alone here. It reads a folder of documents in one call and
  searches them, reads several files of an archive in one call and searches an archive without unpacking
  it, lists the small archives inside an archive at once, and has the archive tools at hand in a folder
  with an archive. Those runs were stopped before they were done and are not published; this one was made
  from the start on the last build, with nothing beside it.
- The check of `desk-find` was wrong in its first form: it refused an answer that named more than three
  other contracts, and the answers of both ways in run 1 named the right one first and then the four others
  that say 0.5% per week or per month, as ruled out. The check now passes an answer that names the right
  document first. Those two answers were checked again after the run, with the fixed check; both pass, and
  their `check.txt` says so. Every other answer passed or failed the same way under both forms.
- The home folder and the account name are replaced in everything kept, and `publish.py` took out the ids
  of the Anthropic account the sessions ran under.
