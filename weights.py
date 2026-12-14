#!/usr/bin/env python3
"""What real work with Claude Code is made of on this Mac: the weights a bench's numbers are summed with.

    bench/weights.py [--days 21] [--json]

Reads the sessions Claude Code keeps in ~/.claude/projects (the bench's own are left out) and says how long
sessions are, how often one starts with a cold prompt cache, and what the money goes to. Nothing leaves the
Mac. One person's sessions are one person's habits: weights worth publishing are the mean of several people's.
"""

import argparse
import json
import os
import statistics
import time
from datetime import datetime
from pathlib import Path

# The price of a session in tokens, as `hata --cost` counts it: a fresh input token is 1, a cache write of an
# hour 2, a cache read 0.1, an output token 5
price = lambda r: r["write"] * 2 + r["read"] * 0.1 + r["input"] + r["output"] * 5
SHORT = 15


def sessions(days):
    found = []
    for log in (Path.home() / ".claude/projects").glob("*/*.jsonl"):
        if "hata-bench" in str(log) or time.time() - os.path.getmtime(log) > days * 86400:
            continue
        requests = {}
        for line in open(log, errors="ignore"):
            if '"usage"' not in line:
                continue
            try:
                entry = json.loads(line)
                message = entry.get("message") or {}
                if entry.get("type") != "assistant" or entry.get("isSidechain") or "usage" not in message:
                    continue
                usage = message["usage"]
                # One request is written once per block of its answer: the last line of an id has its numbers
                requests[message.get("id")] = {
                    "at": datetime.fromisoformat(entry["timestamp"].replace("Z", "+00:00")).timestamp(),
                    "write": usage.get("cache_creation_input_tokens", 0), "read": usage.get("cache_read_input_tokens", 0),
                    "input": usage.get("input_tokens", 0), "output": usage.get("output_tokens", 0)}
            except (ValueError, KeyError):
                continue
        if requests:
            found.append(sorted(requests.values(), key=lambda r: r["at"]))
    return found


def weights(found):
    every = [r for s in found for r in s]
    total = sum(map(price, every)) or 1
    lengths = sorted(len(s) for s in found)
    short = [s for s in found if len(s) <= SHORT]
    # A request after an hour's pause finds nothing in the cache: the whole conversation is written again
    paused = [later for s in found for earlier, later in zip(s, s[1:]) if later["at"] - earlier["at"] > 3600]
    return {
        "sessions": len(found),
        "requests_median": statistics.median(lengths), "requests_mean": round(statistics.mean(lengths)), "requests_p90": lengths[int(len(lengths) * 0.9)],
        "cold_start": sum(s[0]["read"] == 0 for s in found) / len(found),
        "short_sessions": len(short) / len(found),
        "short_price": sum(price(r) for s in short for r in s) / total,
        "first_request_price": sum(price(s[0]) for s in found) / total,
        "after_pause_price": sum(map(price, paused)) / total,
        "cache_read_price": sum(r["read"] * 0.1 for r in every) / total,
        "cache_write_price": sum(r["write"] * 2 for r in every) / total,
        "output_price": sum(r["output"] * 5 for r in every) / total,
        "context_mean": round(sum(r["read"] + r["write"] for r in every) / len(every)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--days", type=int, default=21)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    found = sessions(args.days)
    if not found:
        raise SystemExit("no sessions of Claude Code in that time")
    w = weights(found)
    if args.json:
        print(json.dumps(w, indent=1))
        return
    pc = lambda x: f"{x:.0%}" if x >= 0.095 else f"{x:.1%}"
    print(f"{w['sessions']} sessions in {args.days} days")
    print(f"requests in a session: half have {w['requests_median']:g} or fewer, the mean is {w['requests_mean']}, one in ten has over {w['requests_p90']}")
    print(f"sessions of {SHORT} requests or fewer: {pc(w['short_sessions'])} of the sessions, {pc(w['short_price'])} of the price")
    print(f"a session starts with a cold cache: {pc(w['cold_start'])} of the sessions; first requests are {pc(w['first_request_price'])} of the price")
    print(f"requests after an hour's pause: {pc(w['after_pause_price'])} of the price")
    print(f"the price is cache reads {pc(w['cache_read_price'])}, cache writes {pc(w['cache_write_price'])}, output {pc(w['output_price'])}")
    print(f"a request carries {w['context_mean'] // 1000}k tokens of conversation on average")


if __name__ == "__main__":
    main()
