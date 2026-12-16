# Hata bench: the same tasks by Claude Code alone and with tools beside it

What it answers: when Claude Code is given a task, does it get done, what does it cost and how long does it
take, on its own and with a tool added to it: [Hata](https://usehata.com), Playwright MCP, Orca or Aside.
Every number of a report can be traced to the session it comes from, and anyone with a Mac and a Claude
subscription can run it again.

## Results

### Web tasks, 14 December 2026

Six bugs of a small web app, each fixed three times by Claude Code alone and with each tool: 90 sessions,
every one of them passed its check. Against Claude Code alone, with a 95% interval:

| Way | Done | Cost | Time | Requests |
|---|---|---|---|---|
| Claude Code alone | 18 of 18 | $0.71 | 191 s | 49 |
| with Playwright MCP | 18 of 18 | +9% (+3% … +17%) | −22% (−32% … −10%) | 57 |
| with Orca | 18 of 18 | +7% (−0% … +16%) | +12% (−8% … +36%) | 54 |
| with Aside | 18 of 18 | +3% (−4% … +12%) | −5% (−19% … +10%) | 51 |
| with Hata | 18 of 18 | **−20% (−25% … −15%)** | **−47% (−54% … −40%)** | 34 |

[The full report](results/web-2026-12-14/REPORT.md) · [every session, readable](results/web-2026-12-14/SESSIONS.md) · [what was run](results/web-2026-12-14/README.md)

Every session is kept: its transcript, the changes it made, what the check said, its cost. Each has a
page that shows the task, every step and every answer of a tool, so a number can be checked by reading the
work behind it. One thing is left out of the published transcripts: the system prompt and the definitions
of tools that Claude Code logs with every request. The names of the tools, every call and every answer stay.

### Office tasks, 14 December 2026

Ten tasks with Excel, Word and PowerPoint files, archives and PDFs, each done three times by Claude Code
alone and with Hata: 60 sessions. Against Claude Code alone, with a 95% interval:

| Way | Done | Cost | Time | Requests |
|---|---|---|---|---|
| Claude Code alone | 24 of 30 | $1.22 | 336 s | 64 |
| with Hata | **30 of 30** | **−28% (−33% … −21%)** | **−60% (−73% … −41%)** | 50 |

[The full report](results/office-2026-12-14/REPORT.md) · [every session, readable](results/office-2026-12-14/SESSIONS.md) · [what was run](results/office-2026-12-14/README.md)

### Desk tasks, 14 December 2026

Everyday work with files and archives. Ten tasks, three runs each way.

| Way | Done | Cost | Time |
|---|---|---|---|
| Claude Code alone | 30 of 30 | $0.77 | 176 s |
| with Hata | 30 of 30 | −3% (−6% … 0%) | −46% (−60% … −30%) |

The smallest tasks of the bench (6 to 10 cents each): the same cost, in half the time.
[What was run](results/desk-2026-12-14/README.md) · [report](results/desk-2026-12-14/REPORT.md) ·
[every session](results/desk-2026-12-14/SESSIONS.md)

### Coding tasks on open projects, 14 December 2026

Bugs, a feature and questions on Commander.js and Jinja. Eight tasks, three runs each way.

| Way | Done | Cost | Time |
|---|---|---|---|
| Claude Code alone | 24 of 24 | $0.72 | 168 s |
| with Hata | 24 of 24 | +0% (−5% … +6%) | −12% (−19% … −3%) |

Short tasks (5 to 17 cents each): the same cost, faster in 7 of the 8.
[What was run](results/dev-2026-12-14/README.md) · [report](results/dev-2026-12-14/REPORT.md) ·
[every session](results/dev-2026-12-14/SESSIONS.md)

## What is compared

| Way | What the session has |
|---|---|
| `plain` | Claude Code as installed: Bash, Read, Edit, Write, Glob, Grep, and its built-in skills. |
| `hata` | The same, plus what a session started in Hata has: its tool server, its briefing appended to the system prompt, and its two hooks (a syntax check after an edit, an outline before a long file is read whole). |
| `playwright` | The same as `plain`, plus the Playwright MCP server (`@playwright/mcp`, headless, isolated). |
| `orca` | The same as `plain`, plus what a session started in Orca has for its browser: the `orca` command on the PATH, the variable that names it, and the skill Orca ships for agents. The Orca app runs beside it. |
| `aside` | The same as `plain`, plus Aside's MCP server with its `repl` tool. Its `exec` tool is not allowed: it hands the task to Aside's own agent and model, whose work the bench can neither see nor price. |

The model, the prompt of a task, the permission mode (`acceptEdits`) and the machine are the same for every
way. Sessions run one after another, never side by side; which way goes first changes with every run, so
none of them always finds the prompt cache warm. Before each session a one-word session runs in the same
folder with the same flags, so every way finds the unchanging head of its prompt (the tools, the system
prompt) in the cache: without it a way pays double for that head whenever no session like it ran within
the hour, as after a new build of its tools. `--cold` leaves the warming out.

Every way has the same skills: the ones Claude Code offers on the account the sessions run under, which
include Anthropic's own skills for documents. Claude Code alone is measured at its best out of the box, not
stripped down: in the office tasks of 14 December its sessions called those skills 28 times, the sessions
with Hata twice. No MCP server of the machine's own settings is loaded (`--strict-mcp-config`); each way
adds only its own. In the published runs the skills offered to every session were these 31:

> anthropic-skills: docx, xlsx, pptx, pdf, docs, google-workspace, built-in-browser, chrome-browser,
> computer-use, deep-research, import-memory, morning, skill-creator · cowork-plugin-management:
> cowork-plugin-customizer, create-cowork-plugin · Claude Code's own: dataviz, update-config,
> keybindings-help, code-review, simplify, fewer-permission-prompts, claude-approvals, loop, schedule,
> eval-builder, claude-api, workflow-authoring, run, plugin-authoring, init, security-review

A session's first request in `transcript.jsonl` shows the list it was given; skills differ between
accounts, so compare yours before comparing numbers.

## The tasks

| File | Tasks | Done when |
|---|---|---|
| `tasks-dev.json` | 8 in two open projects: Commander.js 15.1.0 (JavaScript) and Jinja 3.1.6 (Python). In each, a bug told as its user would tell it, several bugs at once, a new feature, and a question about the code | the project's own test suite passes, with tests of the feature the session never saw; the reply names what it must |
| `tasks-web.json` | 6 bugs of a small web app (`webapp/`), told as a user would tell them | `webcheck.mjs` opens the fixed app in Chromium and finds it right: it clicks, fills, measures the layout at 390 px, computes contrast |
| `tasks-release.json` | 1: go through a release checklist of ten points in the same app, with eleven defects seeded | all ten points hold in Chromium |
| `tasks-office.json` | 10: Excel, Word and PowerPoint files edited and made, archives, PDFs, a report from a page | `office/check.py` opens the result and reads it |
| `tasks-desk.json` | 10 of the desk: a file changed inside an archive, a question answered from a month of logs, archives inside an archive, a project packed for a client, a damaged archive, an e-book, folders of documents turned into a table, renamed, searched, brought in line with a price list | `desk/check.py` makes the same files again from their seed and compares: byte for byte where nothing was to change |
| `tasks-mac.json` | 7 done in Mac apps: four bugs of a small Mac app (`macapp/`), told as its user would tell them, a question answered by using it, and a Numbers document turned into Excel and asked about | `mac/check.py` builds the app's model with tests the session never saw; opens the result |

A task gives the agent the symptom or the request and nothing else. The checks and the seeded changes are
not in the folder the agent works in. `run.py --verify` proves that every task fails its check before
anyone has worked on it.

## What is measured

- **Done**: the check passed. Nothing else counts as done, whatever the agent said.
- **Cost**: `total_cost_usd` as Claude Code reports it for the session, not a number of Hata's.
- **Time**: wall-clock seconds of the session, the agent's own waiting included.
- **Requests** and the **price in tokens**: counted from the session log (`hata --cost`), kept as a
  second view: one fresh input token is 1, a cache write 1.25 or 2, a cache read 0.1, an output token 5.

`report.py` sums, for every way, each task's average, and gives the difference from Claude Code alone with
a 95% bootstrap interval over the runs. A difference whose interval holds zero is not a finding. It also
splits the difference in the price into its three parts: the conversation read again on every request,
the new text put into the context, and what the model wrote.

## The evidence

Every run is a folder of `results/`:

    manifest.json                     the model, the versions of everything compared, the version and
                                      checksum of the Hata binary, the commit of this bench, the checksum
                                      of the tasks file, the command
    rows.json                         one row a session: done or not, cost, tokens, time, tool calls
    REPORT.md                         what report.py made of it
    sessions/<task>__<way>__<run>/
        transcript.jsonl              the session as Claude Code logged it, without the system prompt and tool definitions
        claude.json                   what `claude -p` answered, with its own cost and usage
        changes.patch                 what the session changed in its folder
        files/                        the files it made or changed that are not text (.xlsx, .pdf…)
        check.txt                     what the check said
        cost.json                     the session priced part by part

The home folder, the account name and e-mail addresses are replaced in everything that is kept. Before a run
is published, `publish.py` also takes out the ids of the Anthropic account the sessions ran under and any
list of the Mac's own applications a session printed, and makes the readable page of every session and
`SESSIONS.md`: nothing else in the sessions is changed.

## Running it

    ./setup.sh                                    once: the browser and the Pythons of the checks
    ./run.py --tasks tasks-web.json --verify
    ./run.py --tasks tasks-web.json --ways plain,playwright,orca,aside,hata \
        --model claude-sonnet-5-5 --runs 3 --binary /Applications/Hata.app/Contents/MacOS/hata
    ./report.py ~/.cache/hata-bench/results/<when> > REPORT.md

A run that was cut short goes on with `--into <its folder>`. The `hata` way needs the app running, for its
browser and its office tools: either the installed one, or one started for the bench with a profile of its
own (`HATA_STATE=…/state.json HATA_SOCKET=…/tools.sock HATA_BG=1 …/hata`, and `--socket …/tools.sock`).
With `HATA_SOURCE` pointing at a checkout of Hata, the manifest also names the commit the binary was built
from. The tool server of a profile started so asks that profile what agents are permitted, not your own
Hata. "Other Mac apps" is a thing Hata asks the person about, and nobody answers a bench: for
`tasks-mac.json` write `{"all": {"mac": "allow"}}` into the profile's `state.permissions.json`, and let the
app use Accessibility. Those tasks open windows on your Mac (the small app, Numbers) and wait while the
screen is locked: behind the lock the windows of apps come and go, for every way alike.

### The other tools

- **Playwright MCP** needs nothing beforehand: the session starts `npx @playwright/mcp@0.0.87 --headless
  --isolated` itself.
- **Orca**: download the macOS build of Orca from its releases on GitHub (`stablyai/orca`) and unpack it
  into `~/.cache/hata-bench/orca/app`, so that `~/.cache/hata-bench/orca/app/Orca.app` exists, or point
  `ORCA_CLI` at its `orca` command. Start the app once before a run and leave it open. The skill Orca
  gives agents is read from `ORCA_PLUGIN` (by default the one inside the app).
- **Aside**: install the Aside app and its command with Aside's own installer, so that
  `~/.local/bin/aside` exists, and sign in once in the app. The bench lets sessions use its `repl` tool only.
- **Hata**: install the current build from usehata.com and start it, or start a profile of its own for
  the bench as above. Each run names the build of Hata it measured by its date.

A run spends the tokens of your Claude subscription.

## What this bench does not show

- The tasks were written by the authors of Hata. They are published whole, with their checks, so that
  they can be judged; a bench of someone else's tasks would say more.
- The sessions are short: a few to fifteen requests. Work of hundreds of requests in one context, where
  what stays in the context is paid for again and again, is not measured here.
- One model, one machine, one version of everything. Another model may use the tools differently.
- A passed check is not a review: an agent can satisfy a check and still leave poor work behind. The
  patches are kept so that this can be looked at.
- Time includes the model's own speed at that hour, which varies from run to run.

## Authors

Serhii Matsur and Oleksii Rumiantsev, who make [Hata](https://www.usehata.com). Found a mistake in a task,
a check or a number? Open an issue.

## License

MIT, see [LICENSE](LICENSE).
