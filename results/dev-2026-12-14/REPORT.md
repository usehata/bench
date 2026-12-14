# Claude Code alone and with Hata: what the same tasks cost and whether they get done

## tasks-dev.json: 8 tasks, 3 runs of each a way

Model `claude-sonnet-5-5`, Claude Code 2.1.346, Hata, the build of 14 December 2026 (binary sha256 `75dc17cd9797`), @playwright/mcp@0.0.87, macOS 27.0.1 on Apple M2 Pro. Started 2026-12-14 17:25:34 +0200. Evidence: `dev-2026-12-14/`.

| Way | Done | Cost | against alone (95%) | Time | against alone (95%) | Requests | Price in tokens |
|---|---|---|---|---|---|---|---|
| Claude Code alone | 24 of 24 (100%) | $0.72 | — | 168 s | — | 44 | 416k |
| with Hata | 24 of 24 (100%) | $0.72 | +0% (-5% … +6%) | 148 s | -12% (-19% … -3%) | 40 | 417k |

Cost, time and requests are the sums over the tasks of each task's average. The cost is what Claude Code itself reports for the session (`total_cost_usd`); the price in tokens is Hata's own count of the same session (see the manifest for its weights). The interval is a bootstrap over the runs of each task: an interval that holds zero is a difference this run cannot tell from chance.

| Way | Cost: p | better in | without any one task | Time: p | better in | without any one task |
|---|---|---|---|---|---|---|
| with Hata | 0.993 | 5 of 8 tasks | -1% … +1% | 0.041 | 7 of 8 tasks | -14% … -10% |

How firm each difference is. **p** is how often a difference at least as large comes out when, within each task, the sessions of the way and of Claude Code alone are shuffled between the two, 5000 times: the chance of it, were the way no different. **Better in** counts the tasks whose average was lower. **Without any one task** is the difference recomputed with each task left out in turn, the smallest and the largest: a difference that one task makes does not survive it. With 1 ways and two measures compared, a p under 0.025 holds even counted strictly (Bonferroni). Every finding is about these tasks: other tasks may differ.

| Way | Requests | Price in tokens | The conversation read again | New text in the context | What the model wrote |
|---|---|---|---|---|---|
| Claude Code alone | 44 | 416k | 114k (27% of it) | 221k (53% of it) | 81k (19% of it) |
| with Hata | 40 | 417k, +0% | +0% | +2% | -3% |

Where the difference comes from. The price of a session is three things: every request reads the whole conversation so far again, at a tenth of a token each; what is new in a request (the answers of tools, the prompt, and on the first request the descriptions of the tools themselves) is written into the context, at one to two tokens each; and what the model writes (commands, scripts, the answer) costs five each. For a way other than Claude Code alone, each column is that part's difference as a share of the whole price alone: the three add up to the difference in the price. Fewer requests show in the first, shorter answers of tools in the second, work done by one call where a script was written before in the third.

| Task | Claude Code alone | with Hata |
|---|---|---|
| `dev-commander-suggest` | 3/3 · $0.07 ($0.06–$0.07) · 12 s | 3/3 · $0.06 ($0.06–$0.07) · 11 s |
| `dev-commander-bugs` | 3/3 · $0.09 ($0.09–$0.11) · 26 s | 3/3 · $0.10 ($0.09–$0.11) · 28 s |
| `dev-commander-feature` | 3/3 · $0.16 ($0.15–$0.18) · 49 s | 3/3 · $0.16 ($0.13–$0.19) · 45 s |
| `dev-commander-ask` | 3/3 · $0.05 ($0.05–$0.05) · 6 s | 3/3 · $0.05 ($0.05–$0.06) · 5 s |
| `dev-jinja-bugs` | 3/3 · $0.10 ($0.09–$0.11) · 21 s | 3/3 · $0.09 ($0.09–$0.11) · 18 s |
| `dev-jinja-feature` | 3/3 · $0.12 ($0.11–$0.14) · 25 s | 3/3 · $0.12 ($0.11–$0.13) · 27 s |
| `dev-jinja-truncate` | 3/3 · $0.06 ($0.06–$0.07) · 12 s | 3/3 · $0.06 ($0.06–$0.06) · 10 s |
| `dev-jinja-ask` | 3/3 · $0.05 ($0.05–$0.06) · 8 s | 3/3 · $0.06 ($0.06–$0.06) · 7 s |

Each cell: sessions that passed the check / sessions run · the median cost (the least – the most) · the median time.

Tool calls in all sessions of a way: **Claude Code alone** Bash 76, Read 35, Grep 27, Edit 10; **with Hata** Bash 60, hata · code_read 15, hata · code_search 15, Read 10, Edit 10, Grep 4, hata · run 4, ToolSearch 1.

