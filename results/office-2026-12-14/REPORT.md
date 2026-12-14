# Claude Code alone and with Hata: what the same tasks cost and whether they get done

## tasks-office.json: 10 tasks, 3 runs of each a way

Model `claude-sonnet-5-5`, Claude Code 2.1.346, Hata, the build of 14 December 2026 (binary sha256 `2973a6ddde99`), @playwright/mcp@0.0.87, macOS 27.0.1 on Apple M2 Pro. Started 2026-12-14 15:04:12 +0200. Evidence: `office-2026-12-14/`.

| Way | Done | Cost | against alone (95%) | Time | against alone (95%) | Requests | Price in tokens |
|---|---|---|---|---|---|---|---|
| Claude Code alone | 24 of 30 (80%) | $1.22 | — | 336 s | — | 64 | 704k |
| with Hata | 30 of 30 (100%) | $0.88 | -28% (-33% … -21%) | 136 s | -60% (-73% … -41%) | 50 | 516k |

Cost, time and requests are the sums over the tasks of each task's average. The cost is what Claude Code itself reports for the session (`total_cost_usd`); the price in tokens is Hata's own count of the same session (see the manifest for its weights). The interval is a bootstrap over the runs of each task: an interval that holds zero is a difference this run cannot tell from chance.

| Way | Cost: p | better in | without any one task | Time: p | better in | without any one task |
|---|---|---|---|---|---|---|
| with Hata | 0.003 | 7 of 10 tasks | -31% … -21% | 0.105 | 8 of 10 tasks | -63% … -47% |

How firm each difference is. **p** is how often a difference at least as large comes out when, within each task, the sessions of the way and of Claude Code alone are shuffled between the two, 5000 times: the chance of it, were the way no different. **Better in** counts the tasks whose average was lower. **Without any one task** is the difference recomputed with each task left out in turn, the smallest and the largest: a difference that one task makes does not survive it. With 1 ways and two measures compared, a p under 0.025 holds even counted strictly (Bonferroni). Every finding is about these tasks: other tasks may differ.

| Way | Requests | Price in tokens | The conversation read again | New text in the context | What the model wrote |
|---|---|---|---|---|---|
| Claude Code alone | 64 | 704k | 191k (27% of it) | 391k (56% of it) | 122k (17% of it) |
| with Hata | 50 | 516k, -27% | -6% | -14% | -8% |

Where the difference comes from. The price of a session is three things: every request reads the whole conversation so far again, at a tenth of a token each; what is new in a request (the answers of tools, the prompt, and on the first request the descriptions of the tools themselves) is written into the context, at one to two tokens each; and what the model writes (commands, scripts, the answer) costs five each. For a way other than Claude Code alone, each column is that part's difference as a share of the whole price alone: the three add up to the difference in the price. Fewer requests show in the first, shorter answers of tools in the second, work done by one call where a script was written before in the third.

| Task | Claude Code alone | with Hata |
|---|---|---|
| `office-sales` | 2/3 · $0.10 ($0.10–$0.10) · 24 s | 3/3 · $0.09 ($0.09–$0.09) · 13 s |
| `office-contract` | 3/3 · $0.12 ($0.09–$0.12) · 23 s | 3/3 · $0.07 ($0.07–$0.07) · 11 s |
| `office-deck` | 3/3 · $0.27 ($0.18–$0.28) · 47 s | 3/3 · $0.11 ($0.11–$0.11) · 19 s |
| `office-board` | 3/3 · $0.21 ($0.10–$0.22) · 52 s | 3/3 · $0.08 ($0.08–$0.08) · 9 s |
| `office-offer` | 3/3 · $0.08 ($0.08–$0.08) · 16 s | 3/3 · $0.08 ($0.08–$0.10) · 15 s |
| `office-delivery` | 1/3 · $0.09 ($0.08–$0.09) · 24 s | 3/3 · $0.08 ($0.08–$0.08) · 13 s |
| `office-printing` | 1/3 · $0.09 ($0.07–$0.09) · 21 s | 3/3 · $0.10 ($0.08–$0.10) · 13 s |
| `office-orders` | 2/3 · $0.11 ($0.09–$0.12) · 18 s | 3/3 · $0.11 ($0.11–$0.13) · 17 s |
| `office-budget` | 3/3 · $0.10 ($0.10–$0.14) · 18 s | 3/3 · $0.07 ($0.07–$0.08) · 8 s |
| `office-pictures` | 3/3 · $0.12 ($0.07–$0.16) · 18 s | 3/3 · $0.08 ($0.06–$0.08) · 12 s |

Each cell: sessions that passed the check / sessions run · the median cost (the least – the most) · the median time.

Sessions that did not pass, and what the check said:

- `office-orders__plain__1`: the last row is ['Total', None, None, None], the total of all orders is 3170.90
- `office-sales__plain__2`: Summary!B3 stores 77188.3, it is 57076.10
- `office-delivery__plain__2`: the inner archive holds ['._app.log', '._config', '._old', 'app.log', 'config/._app.json', 'config/app.json', 'old/._keep.log', 'old/keep.log']
- `office-printing__plain__2`: stock.pdf does not have the text of its document ('Kestrel 40 Backpack')
- `office-delivery__plain__3`: the inner archive holds ['._app.log', 'app.log', 'config/._app.json', 'config/app.json', 'old/._keep.log', 'old/keep.log']
- `office-printing__plain__3`: stock.pdf does not have the text of its document ('Kestrel 40 Backpack')

Tool calls in all sessions of a way: **Claude Code alone** Bash 153, Read 25, Skill 19; **with Hata** Bash 41, hata · sheet_read 19, hata · slides_read 14, hata · slides_manage 14, ToolSearch 13, hata · sheet_write 12, hata · slides_edit 12, hata · archive_list 12.

