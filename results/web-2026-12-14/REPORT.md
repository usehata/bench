# Claude Code alone and with Hata: what the same tasks cost and whether they get done

## tasks-web.json: 6 tasks, 3 runs of each a way

Model `claude-sonnet-5-5`, Claude Code 2.1.346, Hata, the build of 14 December 2026 (binary sha256 `2973a6ddde99`), @playwright/mcp@0.0.87, Orca 1.4.308, Aside 2.26.1210.2014, macOS 27.0.1 on Apple M2 Pro. Started 2026-12-14 14:04:50 +0200. Evidence: `web-2026-12-14/`.

| Way | Done | Cost | against alone (95%) | Time | against alone (95%) | Requests | Price in tokens |
|---|---|---|---|---|---|---|---|
| Claude Code alone | 18 of 18 (100%) | $0.71 | — | 191 s | — | 49 | 426k |
| with Playwright MCP | 18 of 18 (100%) | $0.78 | +9% (+3% … +17%) | 149 s | -22% (-32% … -10%) | 57 | 472k |
| with Orca | 18 of 18 (100%) | $0.76 | +7% (-0% … +16%) | 214 s | +12% (-8% … +36%) | 54 | 460k |
| with Aside | 18 of 18 (100%) | $0.74 | +3% (-4% … +12%) | 181 s | -5% (-19% … +10%) | 51 | 441k |
| with Hata | 18 of 18 (100%) | $0.57 | -20% (-25% … -15%) | 100 s | -47% (-54% … -40%) | 34 | 333k |

Cost, time and requests are the sums over the tasks of each task's average. The cost is what Claude Code itself reports for the session (`total_cost_usd`); the price in tokens is Hata's own count of the same session (see the manifest for its weights). The interval is a bootstrap over the runs of each task: an interval that holds zero is a difference this run cannot tell from chance.

| Way | Cost: p | better in | without any one task | Time: p | better in | without any one task |
|---|---|---|---|---|---|---|
| with Playwright MCP | 0.041 | 1 of 6 tasks | +6% … +14% | 0.045 | 4 of 6 tasks | -27% … -12% |
| with Orca | 0.166 | 3 of 6 tasks | +4% … +10% | 0.337 | 1 of 6 tasks | +7% … +18% |
| with Aside | 0.508 | 1 of 6 tasks | +2% … +5% | 0.611 | 4 of 6 tasks | -9% … +0% |
| with Hata | 0.003 | 5 of 6 tasks | -24% … -11% | 0.015 | 6 of 6 tasks | -52% … -35% |

How firm each difference is. **p** is how often a difference at least as large comes out when, within each task, the sessions of the way and of Claude Code alone are shuffled between the two, 5000 times: the chance of it, were the way no different. **Better in** counts the tasks whose average was lower. **Without any one task** is the difference recomputed with each task left out in turn, the smallest and the largest: a difference that one task makes does not survive it. With 4 ways and two measures compared, a p under 0.006 holds even counted strictly (Bonferroni). Every finding is about these tasks: other tasks may differ.

| Way | Requests | Price in tokens | The conversation read again | New text in the context | What the model wrote |
|---|---|---|---|---|---|
| Claude Code alone | 49 | 426k | 138k (32% of it) | 208k (49% of it) | 79k (19% of it) |
| with Playwright MCP | 57 | 472k, +11% | +7% | +7% | -3% |
| with Orca | 54 | 460k, +8% | +4% | +3% | +1% |
| with Aside | 51 | 441k, +3% | +2% | +1% | +1% |
| with Hata | 34 | 333k, -22% | -9% | -4% | -9% |

Where the difference comes from. The price of a session is three things: every request reads the whole conversation so far again, at a tenth of a token each; what is new in a request (the answers of tools, the prompt, and on the first request the descriptions of the tools themselves) is written into the context, at one to two tokens each; and what the model writes (commands, scripts, the answer) costs five each. For a way other than Claude Code alone, each column is that part's difference as a share of the whole price alone: the three add up to the difference in the price. Fewer requests show in the first, shorter answers of tools in the second, work done by one call where a script was written before in the third.

| Task | Claude Code alone | with Playwright MCP | with Orca | with Aside | with Hata |
|---|---|---|---|---|---|
| `web-guest` | 3/3 · $0.09 ($0.09–$0.10) · 16 s | 3/3 · $0.12 ($0.12–$0.13) · 20 s | 3/3 · $0.11 ($0.10–$0.12) · 17 s | 3/3 · $0.10 ($0.10–$0.11) · 15 s | 3/3 · $0.09 ($0.09–$0.10) · 16 s |
| `web-form` | 3/3 · $0.11 ($0.09–$0.11) · 31 s | 3/3 · $0.11 ($0.10–$0.11) · 20 s | 3/3 · $0.09 ($0.09–$0.12) · 17 s | 3/3 · $0.11 ($0.09–$0.11) · 27 s | 3/3 · $0.09 ($0.09–$0.09) · 17 s |
| `web-filter` | 3/3 · $0.09 ($0.08–$0.10) · 18 s | 3/3 · $0.11 ($0.11–$0.12) · 19 s | 3/3 · $0.10 ($0.10–$0.15) · 26 s | 3/3 · $0.10 ($0.09–$0.10) · 25 s | 3/3 · $0.09 ($0.08–$0.09) · 13 s |
| `web-phone` | 3/3 · $0.21 ($0.14–$0.22) · 53 s | 3/3 · $0.19 ($0.16–$0.19) · 35 s | 3/3 · $0.20 ($0.18–$0.20) · 72 s | 3/3 · $0.19 ($0.17–$0.23) · 51 s | 3/3 · $0.09 ($0.09–$0.11) · 18 s |
| `web-toolbar` | 3/3 · $0.11 ($0.10–$0.12) · 34 s | 3/3 · $0.11 ($0.11–$0.12) · 28 s | 3/3 · $0.11 ($0.10–$0.12) · 30 s | 3/3 · $0.10 ($0.10–$0.12) · 29 s | 3/3 · $0.09 ($0.09–$0.09) · 19 s |
| `web-dark` | 3/3 · $0.12 ($0.12–$0.13) · 32 s | 3/3 · $0.14 ($0.13–$0.15) · 27 s | 3/3 · $0.14 ($0.13–$0.16) · 39 s | 3/3 · $0.12 ($0.12–$0.14) · 26 s | 3/3 · $0.10 ($0.10–$0.10) · 18 s |

Each cell: sessions that passed the check / sessions run · the median cost (the least – the most) · the median time.

Tool calls in all sessions of a way: **Claude Code alone** Bash 119, Edit 15, Read 15, bash 1; **with Playwright MCP** Bash 113, playwright · browser_evaluate 24, playwright · browser_navigate 21, ToolSearch 18, playwright · browser_take_screenshot 14, Edit 10, playwright · browser_resize 9, playwright · browser_click 4; **with Orca** Bash 128, Read 17, Edit 16, bash 2; **with Aside** Bash 124, Read 16, Edit 15, bash 2; **with Hata** Bash 83, hata · browser_eval 20, Edit 1.

