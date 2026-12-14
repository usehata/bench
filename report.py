#!/usr/bin/env python3
"""The report of bench runs, written from what the runs kept and from nothing else:

    bench/report.py RUN_FOLDER [RUN_FOLDER...] > REPORT.md

Every number in it can be traced to the sessions it comes from: each run folder holds, for every session,
the transcript, what the session changed, what the check answered, and what Claude Code said it cost.
"""
import json, random, statistics, sys, time
from collections import defaultdict
from pathlib import Path

BASE = "plain"
NAMES = {"plain": "Claude Code alone", "hata": "with Hata", "playwright": "with Playwright MCP", "aside": "with Aside", "orca": "with Orca"}


def mean(values):
    return sum(values) / len(values) if values else 0.0


def total(cells, way, tasks, key, pick=mean):
    """The sum over the tasks of what a way spent on each, on average"""
    return sum(pick([row.get(key) or 0 for row in cells[task, way]]) for task in tasks)


def interval(cells, way, tasks, key, rounds=4000):
    """How far the difference from the base may be chance: the runs of every task are drawn anew, with
    repeats, many times over, and the middle 95% of the differences is told"""
    rng, found = random.Random(1), []
    for _ in range(rounds):
        draw = lambda w: sum(mean([(rng.choice(cells[task, w]).get(key) or 0) for _ in cells[task, w]]) for task in tasks)
        base = draw(BASE)
        if base:
            found.append(draw(way) / base - 1)
    found.sort()
    return (found[int(len(found) * 0.025)], found[int(len(found) * 0.975)]) if found else (0.0, 0.0)


# The price of a session in tokens is these three and nothing else. What is new in a request is whatever
# the price holds beside the other two: the fresh input and what was written to the cache, at its weight.
PARTS = [
    ("The conversation read again", lambda row: 0.1 * (row.get("cache_read") or 0)),
    ("New text in the context", lambda row: max(0.0, (row.get("price") or 0) - 0.1 * (row.get("cache_read") or 0) - 5 * (row.get("output_tokens") or 0))),
    ("What the model wrote", lambda row: 5 * (row.get("output_tokens") or 0)),
]


def part(cells, way, tasks, of):
    return sum(mean([of(row) if row.get("price") else 0.0 for row in cells[task, way]]) for task in tasks)


def parts(cells, ways, tasks):
    """Where the difference in the price comes from: each of the three parts of a way against the same
    part of the base, as a share of the base's whole price, so that the three add up to the difference"""
    whole = total(cells, BASE, tasks, "price")
    if BASE not in ways or not whole or len(ways) < 2:
        return []
    out = ["| Way | Requests | Price in tokens | " + " | ".join(name for name, _ in PARTS) + " |", "|---|---|---|" + "---|" * len(PARTS)]
    for way in ways:
        line = [NAMES.get(way, way), f"{total(cells, way, tasks, 'requests'):.0f}"]
        mine = total(cells, way, tasks, "price")
        if way == BASE:
            line.append(f"{mine / 1000:.0f}k")
            line += [f"{part(cells, way, tasks, of) / 1000:.0f}k ({part(cells, way, tasks, of) / whole * 100:.0f}% of it)" for _, of in PARTS]
        else:
            line.append(f"{mine / 1000:.0f}k, {percent(mine / whole - 1)}")
            line += [f"{percent((part(cells, way, tasks, of) - part(cells, BASE, tasks, of)) / whole)}" for _, of in PARTS]
        out.append("| " + " | ".join(line) + " |")
    out += ["", "Where the difference comes from. The price of a session is three things: every request reads the whole conversation so far again, at a tenth of a token each; what is new in a request (the answers of tools, the prompt, and on the first request the descriptions of the tools themselves) is written into the context, at one to two tokens each; and what the model writes (commands, scripts, the answer) costs five each. For a way other than Claude Code alone, each column is that part's difference as a share of the whole price alone: the three add up to the difference in the price. Fewer requests show in the first, shorter answers of tools in the second, work done by one call where a script was written before in the third.", ""]
    return out


def permuted(cells, way, tasks, key, rounds=5000):
    """How often a difference at least this large comes out when, within every task, the sessions of the
    way and of Claude Code alone are shuffled between the two: the chance of it, were the way no different"""
    seen = total(cells, way, tasks, key) / total(cells, BASE, tasks, key) - 1
    rng = random.Random(1)
    beyond = 0
    for _ in range(rounds):
        mine = theirs = 0.0
        for task in tasks:
            values = [row.get(key) or 0 for row in cells[task, way] + cells[task, BASE]]
            rng.shuffle(values)
            n = len(cells[task, way])
            mine, theirs = mine + mean(values[:n]), theirs + mean(values[n:])
        beyond += abs(mine / theirs - 1) >= abs(seen) - 1e-12
    return beyond / rounds


def firmness(cells, ways, tasks):
    """How firm each difference is: its chance under shuffling, in how many tasks the way did better, and
    the difference again with each task left out in turn"""
    if BASE not in ways or len(tasks) < 2:
        return []
    out = ["| Way | Cost: p | better in | without any one task | Time: p | better in | without any one task |", "|---|---|---|---|---|---|---|"]
    for way in [w for w in ways if w != BASE]:
        line = [NAMES.get(way, way)]
        for key in ("dollars", "seconds"):
            better = sum(mean([r[key] for r in cells[t, way]]) < mean([r[key] for r in cells[t, BASE]]) for t in tasks)
            left = [total(cells, way, rest, key) / total(cells, BASE, rest, key) - 1 for rest in ([x for x in tasks if x != t] for t in tasks)]
            line += [f"{permuted(cells, way, tasks, key):.3f}", f"{better} of {len(tasks)} tasks", f"{percent(min(left))} … {percent(max(left))}"]
        out.append("| " + " | ".join(line) + " |")
    out += ["", f"How firm each difference is. **p** is how often a difference at least as large comes out when, within each task, the sessions of the way and of Claude Code alone are shuffled between the two, {5000} times: the chance of it, were the way no different. **Better in** counts the tasks whose average was lower. **Without any one task** is the difference recomputed with each task left out in turn, the smallest and the largest: a difference that one task makes does not survive it. With {len(ways) - 1} ways and two measures compared, a p under {0.05 / (2 * (len(ways) - 1)):.3f} holds even counted strictly (Bonferroni). Every finding is about these tasks: other tasks may differ.", ""]
    return out


def percent(value):
    return f"{value * 100:+.0f}%"


def money(value):
    return f"${value:.2f}"


def section(folder):
    rows = json.loads((folder / "rows.json").read_text())
    about = json.loads((folder / "manifest.json").read_text())
    cells = defaultdict(list)
    for row in rows:
        cells[row["task"], row["way"]].append(row)
    ways = [way for way in about["ways"] if any(way == w for _, w in cells)]
    tasks = [task for task in about["tasks"] if all(cells[task, way] for way in ways)]
    runs = min(len(cells[task, way]) for task in tasks for way in ways) if tasks else 0
    out = [f"## {about['tasks_file']}: {len(tasks)} tasks, {runs} runs of each a way", ""]
    built = time.strftime("%-d %B %Y", time.strptime(about["started"][:10], "%Y-%m-%d"))
    hata = f"Hata, the build of {built}" + (" with uncommitted changes" if about.get("hata_uncommitted") else "") + f" (binary sha256 `{about.get('hata_binary_sha256', '')[:12]}`)"
    others = [about.get("playwright_mcp", "")] + [f"{name} {about[key]}" for name, key in (("Orca", "orca_cli"), ("Aside", "aside_cli")) if about.get(key) and key.split("_")[0] in " ".join(about["ways"])]
    out += [f"Model `{about['model']}`, Claude Code {about['claude_code'].split(' ')[0]}, {hata}, " + ", ".join(o for o in others if o) + f", macOS {about['macos']} on {about['machine']}. Started {about['started']}. Evidence: `{folder.name}/`.", ""]
    out += ["| Way | Done | Cost | against alone (95%) | Time | against alone (95%) | Requests | Price in tokens |", "|---|---|---|---|---|---|---|---|"]
    for way in ways:
        mine = [row for task in tasks for row in cells[task, way]]
        done = sum(row["passed"] for row in mine)
        line = [NAMES.get(way, way), f"{done} of {len(mine)} ({done / len(mine) * 100:.0f}%)", money(total(cells, way, tasks, "dollars"))]
        for key in ["dollars", "seconds"]:
            if key == "seconds":
                line.append(f"{total(cells, way, tasks, 'seconds'):.0f} s")
            if way == BASE or BASE not in ways:
                line.append("—")
            else:
                low, high = interval(cells, way, tasks, key)
                line.append(f"{percent(total(cells, way, tasks, key) / total(cells, BASE, tasks, key) - 1)} ({percent(low)} … {percent(high)})")
        line += [f"{total(cells, way, tasks, 'requests'):.0f}", f"{total(cells, way, tasks, 'price') / 1000:.0f}k"]
        out.append("| " + " | ".join(line) + " |")
    out += ["", "Cost, time and requests are the sums over the tasks of each task's average. The cost is what Claude Code itself reports for the session (`total_cost_usd`); the price in tokens is Hata's own count of the same session (see the manifest for its weights). The interval is a bootstrap over the runs of each task: an interval that holds zero is a difference this run cannot tell from chance.", ""]
    out += firmness(cells, ways, tasks)
    out += parts(cells, ways, tasks)
    out += ["| Task | " + " | ".join(NAMES.get(way, way) for way in ways) + " |", "|---|" + "---|" * len(ways)]
    for task in tasks:
        line = [f"`{task}`"]
        for way in ways:
            mine = cells[task, way]
            costs = [row.get("dollars") or 0 for row in mine]
            line.append(f"{sum(row['passed'] for row in mine)}/{len(mine)} · {money(statistics.median(costs))} ({money(min(costs))}–{money(max(costs))}) · {statistics.median([row['seconds'] for row in mine]):.0f} s")
        out.append("| " + " | ".join(line) + " |")
    out += ["", "Each cell: sessions that passed the check / sessions run · the median cost (the least – the most) · the median time.", ""]
    failed = [row for row in rows if not row["passed"]]
    if failed:
        out += ["Sessions that did not pass, and what the check said:", ""]
        out += [f"- `{row['log']}`: {row['note'].strip().splitlines()[-1][:200] if row['note'].strip() else 'no output'}" for row in failed] + [""]
    used = defaultdict(lambda: defaultdict(int))
    for row in rows:
        for tool, calls in (row.get("tools") or {}).items():
            used[row["way"]][tool] += calls
    out += ["Tool calls in all sessions of a way: " + "; ".join(f"**{NAMES.get(way, way)}** " + ", ".join(f"{tool} {calls}" for tool, calls in sorted(used[way].items(), key=lambda kv: -kv[1])[:8]) for way in ways) + ".", ""]
    return out


if __name__ == "__main__":
    lines = ["# Claude Code alone and with Hata: what the same tasks cost and whether they get done", ""]
    for name in sys.argv[1:]:
        lines += section(Path(name))
    print("\n".join(lines))
