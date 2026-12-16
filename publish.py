#!/usr/bin/env python3
"""A run made ready to be published: what must not leave the machine is taken out of every session, and
every session gets a page that can be read without opening its JSON.

    ./publish.py ~/.cache/hata-bench/results/<run> results/<name>

What is taken out, in every file kept:
- the ids of the Anthropic account and organisation the sessions ran under (they become zeros);
- the home folder and the account name (run.py does this already; done again here);
- a list of the Mac's own applications, when a session printed one (looking for a browser, say): the
  tool's answer is replaced by a line that says it was left out;
- the system prompt and the definitions of tools that Claude Code logs with every request: the names of the
  tools stay, their descriptions and schemas are replaced by a line that says they were left out.
Nothing else is changed: the task, the tool calls, the answers of tools, the replies, the costs stay as
they were. The files are written anew only where something was taken out.
"""
import json, os, re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ZERO = "00000000-0000-0000-0000-000000000000"
APPS = re.compile(r"[\w][\w .+&'()-]*\.app\b")
APPS_LEFT_OUT = "[A list of the applications of the Mac the bench ran on is left out here.]"
LEFT_OUT = ("[Left out of the published copy: the system prompt and the definitions of tools. "
            "The calls of tools and their answers are kept.]")
PROMPT_MARKS = ("You are running inside Hata", "The tools of Hata", "__SYSTEM_PROMPT_DYNAMIC_BOUNDARY__",
                "You are Claude Code", "MCP Server Instructions", "<function>{")
PROMPT_KEYS = {"systemPrompt", "cliPrefix", "system"}
NAMES = {"plain": "Claude Code alone", "hata": "with Hata", "playwright": "with Playwright MCP",
         "orca": "with Orca", "aside": "with Aside"}


def ids_of(sessions):
    """The account and organisation ids the sessions ran under"""
    found = set()
    for transcript in sessions.glob("*/transcript.jsonl"):
        for line in transcript.read_text().splitlines():
            if '"session-owner"' in line:
                row = json.loads(line)
                found.update(v for k, v in row.items() if k.endswith("Uuid") and v and v != ZERO)
    return found


def cleaned(value, ids):
    """Every string in a JSON value, with the ids and a list of the Mac's applications taken out"""
    if isinstance(value, dict):
        return {k: cleaned(v, ids) for k, v in value.items()}
    if isinstance(value, list):
        return [cleaned(v, ids) for v in value]
    if isinstance(value, str):
        if len(APPS.findall(value)) >= 12:
            return APPS_LEFT_OUT
        for one in ids:
            # Whole, or cut short in a summary ("1a2b3c4d-5e6f-…")
            value = re.sub(re.escape(one[:8]) + r"[0-9a-f-]*", ZERO, value)
        home = str(Path.home())
        value = value.replace(home, "/Users/USER").replace(home.replace("/", "-"), "-Users-USER")
        # A summary cut short inside the home folder's name: "/Users/na…"
        return re.sub(r"/Users/[^/\s\"…]+(?=…)", "/Users/USER", value)
    return value


def without_prompts(value):
    """A line of a transcript without the system prompt and the definitions of tools"""
    if isinstance(value, dict):
        if "input_schema" in value or "inputSchema" in value or (
                "name" in value and "description" in value and len(value) <= 6):
            return {"name": value.get("name"), "left_out": LEFT_OUT}
        return {k: (LEFT_OUT if k in PROMPT_KEYS and isinstance(v, (list, str)) else without_prompts(v))
                for k, v in value.items()}
    if isinstance(value, list):
        return [without_prompts(v) for v in value]
    if isinstance(value, str) and any(mark in value for mark in PROMPT_MARKS):
        return LEFT_OUT
    return value


def row_without_prompts(row):
    if isinstance(row, dict) and row.get("type") == "api-request-blob" and (row.get("message") or {}).get("role") == "system":
        row = {**row, "message": {**row["message"], "content": LEFT_OUT}}
    return without_prompts(row)


def clean_file(path, ids):
    text = path.read_text(errors="replace")
    if path.suffix == ".jsonl":
        def one(line):
            # A line the log wrote that is not quite JSON (an escape it does not know) is cleaned as text
            try:
                return json.dumps(cleaned(row_without_prompts(json.loads(line)), ids), ensure_ascii=False)
            except ValueError:
                if any(mark in line for mark in PROMPT_MARKS) or "input_schema" in line:
                    return json.dumps({"type": "left-out", "note": LEFT_OUT})
                return cleaned(line, ids)
        new = "\n".join(one(line) for line in text.splitlines() if line.strip()) + "\n"
    elif path.suffix == ".json":
        new = json.dumps(cleaned(json.loads(text), ids), indent=1, ensure_ascii=False) + "\n"
    else:
        new = cleaned(text, ids)
    if new != text:
        path.write_text(new)
        return True
    return False


def short(text, most):
    text = text.strip()
    return text if len(text) <= most else text[:most].rstrip() + f"\n… ({len(text) - most} more characters in transcript.jsonl)"


def fenced(text, lang=""):
    fence = "```"
    while fence in text:
        fence += "`"
    return f"{fence}{lang}\n{text}\n{fence}"


def answer_text(content):
    if isinstance(content, str):
        return content
    parts = []
    for block in content or []:
        if block.get("type") == "text":
            parts.append(block["text"])
        elif block.get("type") == "image":
            parts.append("[a picture]")
    return "\n".join(parts)


def page(folder, row, task):
    """The session as a page: what it was asked, every step it took, what it answered, what the check said"""
    rows = []
    for line in (folder / "transcript.jsonl").read_text().splitlines():
        try:
            rows.append(json.loads(line))
        except ValueError:
            pass  # a line the log wrote that is not quite JSON is kept in the file, not shown on the page
    way = NAMES.get(row["way"], row["way"])
    out = [f"# `{row['task']}` {way}, run {row['run']}", "",
           f"**{'Done' if row['passed'] else 'Not done'}** · ${row['dollars']:.3f} as Claude Code reports it · "
           f"{row['seconds']} s · {row['requests']} requests · price in tokens {row['price'] / 1000:.0f}k", "",
           "The files of this session: [transcript.jsonl](transcript.jsonl) (the session as Claude Code logged it, without the system prompt and the definitions of tools), "
           "[claude.json](claude.json), [cost.json](cost.json), [changes.patch](changes.patch), [check.txt](check.txt).", "",
           "## The task", "", fenced(task["prompt"]), "", "## What it did", ""]
    step = 0
    for r in rows:
        if r.get("type") not in ("user", "assistant") or r.get("isMeta"):
            continue
        content = (r.get("message") or {}).get("content")
        if r["type"] == "user" and isinstance(content, str):
            continue
        for block in content if isinstance(content, list) else []:
            kind = block.get("type")
            if kind == "text" and r["type"] == "assistant" and block["text"].strip():
                out += [f"> {line}" if line else ">" for line in block["text"].strip().splitlines()] + [""]
            elif kind == "tool_use":
                step += 1
                name = block["name"].replace("mcp__", "").replace("__", " · ")
                given = block["input"]
                shown = given["command"] if isinstance(given, dict) and "command" in given and set(given) <= {"command", "description", "timeout"} else json.dumps(given, indent=1, ensure_ascii=False)
                out += [f"**{step}. {name}**", "", fenced(short(shown, 1500)), ""]
            elif kind == "tool_result":
                said = answer_text(block.get("content"))
                out += ["<details><summary>its answer</summary>", "", fenced(short(said, 2500)), "", "</details>", ""]
    check = (folder / "check.txt").read_text().strip() if (folder / "check.txt").exists() else ""
    patch = (folder / "changes.patch").read_text() if (folder / "changes.patch").exists() else ""
    out += ["## What the check said", "", fenced(check or "(nothing)"), ""]
    if patch.strip():
        out += ["## What it changed", "", fenced(short(patch, 12000), "diff"), ""]
    (folder / "README.md").write_text("\n".join(out))


def index(target, rows, order):
    """SESSIONS.md: every session of the run, by task and way, each a link to its page"""
    ways = [w for w in NAMES if any(r["way"] == w for r in rows)]
    out = ["# Every session of this run", "",
           "Each cell is one task done one way: a link to every run of it, with what it cost and how long it took. "
           "✓ the check passed, ✗ it did not.", "",
           "| Task | " + " | ".join(NAMES[w] for w in ways) + " |", "|---|" + "---|" * len(ways)]
    for task in [t for t in order if any(r["task"] == t for r in rows)]:
        cells = []
        for way in ways:
            runs = sorted((r for r in rows if r["task"] == task and r["way"] == way), key=lambda r: r["run"])
            cells.append("<br>".join(f"[{'✓' if r['passed'] else '✗'} ${r['dollars']:.2f} · {r['seconds']} s](sessions/{r['log']}/README.md)" for r in runs))
        out.append(f"| `{task}` | " + " | ".join(cells) + " |")
    (target / "SESSIONS.md").write_text("\n".join(out) + "\n")


def main():
    source, target = Path(sys.argv[1]).expanduser(), Path(sys.argv[2])
    if target.resolve() != source.resolve():
        target.mkdir(parents=True, exist_ok=True)
        for name in ("manifest.json", "rows.json"):
            shutil.copy2(source / name, target / name)
        shutil.copytree(source / "sessions", target / "sessions", dirs_exist_ok=True)
    sessions = target / "sessions"
    ids = ids_of(sessions)
    changed = sum(clean_file(f, ids) for f in sorted(sessions.rglob("*")) if f.is_file() and f.suffix in (".jsonl", ".json", ".txt", ".patch"))
    for name in ("manifest.json", "rows.json"):
        changed += clean_file(target / name, ids)
    manifest = json.loads((target / "manifest.json").read_text())
    tasks = {t["id"]: t for t in json.loads((HERE / manifest["tasks_file"]).read_text())}
    rows = json.loads((target / "rows.json").read_text())
    for row in rows:
        page(sessions / row["log"], row, tasks[row["task"]])
    index(target, rows, list(tasks))
    left = [f for f in sessions.rglob("*") if f.is_file() and any(one in f.read_text(errors="ignore") for one in ids)]
    print(f"{len(rows)} sessions, {changed} files cleaned, {len(ids)} ids taken out; left anywhere: {len(left)}")


if __name__ == "__main__":
    main()
