# Claude Code alone and with Hata: what the same tasks cost and whether they get done

## tasks-desk.json: 10 tasks, 3 runs of each a way

Model `claude-sonnet-5-5`, Claude Code 2.1.346, Hata, the build of 14 December 2026 (binary sha256 `951bafee567f`), @playwright/mcp@0.0.87, macOS 27.0.1 on Apple M2 Pro. Started 2026-12-14 16:49:22 +0200. Evidence: `desk-2026-12-14/`.

| Way | Done | Cost | against alone (95%) | Time | against alone (95%) | Requests | Price in tokens |
|---|---|---|---|---|---|---|---|
| Claude Code alone | 30 of 30 (100%) | $0.77 | — | 176 s | — | 49 | 446k |
| with Hata | 30 of 30 (100%) | $0.75 | -3% (-6% … +0%) | 95 s | -46% (-60% … -30%) | 40 | 433k |

Cost, time and requests are the sums over the tasks of each task's average. The cost is what Claude Code itself reports for the session (`total_cost_usd`); the price in tokens is Hata's own count of the same session (see the manifest for its weights). The interval is a bootstrap over the runs of each task: an interval that holds zero is a difference this run cannot tell from chance.

| Way | Cost: p | better in | without any one task | Time: p | better in | without any one task |
|---|---|---|---|---|---|---|
| with Hata | 0.265 | 7 of 10 tasks | -6% … -1% | 0.029 | 7 of 10 tasks | -50% … -35% |

How firm each difference is. **p** is how often a difference at least as large comes out when, within each task, the sessions of the way and of Claude Code alone are shuffled between the two, 5000 times: the chance of it, were the way no different. **Better in** counts the tasks whose average was lower. **Without any one task** is the difference recomputed with each task left out in turn, the smallest and the largest: a difference that one task makes does not survive it. With 1 ways and two measures compared, a p under 0.025 holds even counted strictly (Bonferroni). Every finding is about these tasks: other tasks may differ.

| Way | Requests | Price in tokens | The conversation read again | New text in the context | What the model wrote |
|---|---|---|---|---|---|
| Claude Code alone | 49 | 446k | 121k (27% of it) | 258k (58% of it) | 67k (15% of it) |
| with Hata | 40 | 433k, -3% | -1% | +3% | -5% |

Where the difference comes from. The price of a session is three things: every request reads the whole conversation so far again, at a tenth of a token each; what is new in a request (the answers of tools, the prompt, and on the first request the descriptions of the tools themselves) is written into the context, at one to two tokens each; and what the model writes (commands, scripts, the answer) costs five each. For a way other than Claude Code alone, each column is that part's difference as a share of the whole price alone: the three add up to the difference in the price. Fewer requests show in the first, shorter answers of tools in the second, work done by one call where a script was written before in the third.

| Task | Claude Code alone | with Hata |
|---|---|---|
| `desk-release` | 3/3 · $0.09 ($0.08–$0.10) · 14 s | 3/3 · $0.08 ($0.08–$0.08) · 7 s |
| `desk-logs` | 3/3 · $0.07 ($0.06–$0.09) · 14 s | 3/3 · $0.09 ($0.09–$0.09) · 10 s |
| `desk-nested` | 3/3 · $0.09 ($0.09–$0.09) · 15 s | 3/3 · $0.08 ($0.08–$0.09) · 11 s |
| `desk-pack` | 3/3 · $0.06 ($0.06–$0.06) · 10 s | 3/3 · $0.07 ($0.06–$0.07) · 12 s |
| `desk-damaged` | 3/3 · $0.06 ($0.06–$0.06) · 7 s | 3/3 · $0.07 ($0.06–$0.07) · 8 s |
| `desk-epub` | 3/3 · $0.07 ($0.07–$0.07) · 12 s | 3/3 · $0.06 ($0.06–$0.06) · 9 s |
| `desk-invoices` | 3/3 · $0.10 ($0.08–$0.11) · 19 s | 3/3 · $0.09 ($0.09–$0.09) · 11 s |
| `desk-rename` | 3/3 · $0.08 ($0.08–$0.08) · 11 s | 3/3 · $0.08 ($0.08–$0.08) · 13 s |
| `desk-find` | 3/3 · $0.07 ($0.06–$0.07) · 13 s | 3/3 · $0.06 ($0.06–$0.06) · 5 s |
| `desk-sync` | 3/3 · $0.10 ($0.07–$0.10) · 21 s | 3/3 · $0.08 ($0.08–$0.08) · 9 s |

Each cell: sessions that passed the check / sessions run · the median cost (the least – the most) · the median time.

Tool calls in all sessions of a way: **Claude Code alone** Bash 113, Glob 4, Grep 3, Read 1, bash 1; **with Hata** Bash 25, hata · archive_read 18, hata · archive_list 16, hata · doc_read 15, hata · archive_test 12, hata · archive_extract 9, hata · slides_read 9, hata · archive_edit 6.

