#!/usr/bin/env python3
"""The same tasks done by Claude Code alone and by Claude Code with another tool beside it (Hata,
Playwright MCP, Orca, Aside): what each cost, how long it took and whether it was done.

Every task runs in a fresh folder made for it, with no history to look the answer up in: a small project
of the bench with bugs seeded into it, or files made anew by a script of the bench. A task is done when its
check passes. The session log of every run is priced with `hata --cost`.

    ./run.py --tasks tasks-web.json --verify          every task fails its check before any work (no model is called)
    ./run.py --tasks tasks-web.json --ways plain,playwright,orca,aside,hata --runs 3 --model claude-sonnet-5-5
    ./run.py --tasks tasks-office.json --only office-sales --ways hata --binary /Applications/Hata.app/Contents/MacOS/hata

A task may also be work on another project (`repo`: a folder of HATA_BENCH_DIR/repos, fetched once),
several bugs at once (`breaks`), and work checked by what the session never saw: the files of `after`
are put into the copy when the session has ended, before `check` runs.
A task done in a Mac app says `screen` (it waits while the screen is locked) and `tidy`: a command that
closes what a session may have left open, run before the task and after it.

A run spends the tokens of your Claude subscription: six tasks five ways three times is ninety sessions.
The `hata` way uses the tool server and the briefing of the installed app (HATA_SUPPORT, by default
~/Library/Application Support/Hata), so install the build you want to measure first.
"""
import argparse, hashlib, json, os, platform, re, shutil, subprocess, sys, time, uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUPPORT = Path(os.environ.get("HATA_SUPPORT", Path.home() / "Library/Application Support/Hata"))
WORK = Path(os.environ.get("HATA_BENCH_DIR", Path.home() / ".cache/hata-bench"))


def sh(command, cwd, timeout=1800, env=None):
    done = subprocess.run(command, cwd=cwd, shell=True, capture_output=True, text=True, timeout=timeout, env=env)
    return done.returncode, done.stdout + done.stderr


def copy_of(task, way):
    """The project as it stands now, with the task's bugs in it and one commit that tells nothing"""
    # Always the same folder: the build of the copy is then kept between the tasks, and there is one of it
    # --verify has a folder of its own: it may be asked while a run is going on in the other
    place = WORK / ("copy-verify" if way == "verify" else "copy")
    tidied(task)
    shutil.rmtree(place, ignore_errors=True)
    place.mkdir(parents=True)
    if task.get("setup"):
        # Files made anew for the session by a script of the bench
        code, out = sh(filled(task["setup"]), place)
        if code:
            sys.exit(f"{task['id']}: its files were not made: {out[-400:]}")
        return seeded_copy(task, place)
    if task.get("dir"):
        # A small project kept in the bench itself
        shutil.copytree(HERE / task["dir"], place, dirs_exist_ok=True, ignore=shutil.ignore_patterns("build", ".DS_Store"))
        return seeded_copy(task, place)
    if not task.get("repo"):
        sys.exit(f"{task['id']}: a task needs its files: setup, dir or repo")
    source = WORK / "repos" / task["repo"]
    # The files get the time of the copying, not their own (tar -m): a file that is older than the last
    # build would not be built again, and the task would start with the bugs of the task before it
    code, out = sh(f"git ls-files -co --exclude-standard -z | tar -cf - --null -T - | tar -xmf - -C '{place}'", source)
    if code:
        sys.exit(f"cannot copy the project: {out}")
    return seeded_copy(task, place)


def screen_locked():
    code, out = sh("ioreg -n Root -d1 -a", WORK, timeout=30)
    return bool(re.search(r"<key>CGSSessionScreenIsLocked</key>\s*<true/>", out))


def tidied(task):
    """What a session may leave open on the Mac (an app it started, a document in one) is closed: the next
    session starts from the same desk"""
    if task.get("tidy"):
        sh(filled(task["tidy"]), WORK, timeout=120)


def filled(command):
    return command.replace("{bench}", str(HERE)).replace("{python}", str(WORK / "venvs/office/bin/python"))


def seeded_copy(task, place):
    for seeded in task.get("breaks", [task["break"]] if task.get("break") else []):
        file = place / seeded["file"]
        text = file.read_text()
        if text.count(seeded["find"]) != 1:
            sys.exit(f"{task['id']}: the place for its bug is found {text.count(seeded['find'])} times in {seeded['file']}, not once")
        file.write_text(text.replace(seeded["find"], seeded["replace"]))
    for name, text in task.get("files", {}).items():
        (place / name).parent.mkdir(parents=True, exist_ok=True)
        (place / name).write_text(text)
    sh("git init -q && git add -A && git -c user.name=bench -c user.email=bench@localhost commit -qm Import", place)
    # What the project needs to run its tests, made once and kept beside the copies: not a part of the project
    for name, target in task.get("link", {}).items():
        (place / name).symlink_to(WORK / target)
        with open(place / ".git/info/exclude", "a") as exclude:
            exclude.write(f"{name}\n")
    return place


def build_env():
    # pip installs into a folder of the task alone: a session leaves the machine's own Python as it found it
    return {**os.environ, "PIP_REQUIRE_VIRTUALENV": "1"}


def passed(task, place, reply):
    for name, text in task.get("after", {}).items():
        (place / name).parent.mkdir(parents=True, exist_ok=True)
        (place / name).write_text(text)
    if "check" in task:
        # What the session answered, for a check that also wants a thing said
        (place / ".reply").write_text(reply)
        code, out = sh(filled(task["check"]), place, env=build_env())
        return code == 0, out[-1500:]
    missing = [word for word in task["expect"] if word.lower() not in reply.lower()]
    return not missing, f"missing: {missing}" if missing else ""


def log_of(session):
    # Claude Code keeps its logs under the account it runs as
    found = list((Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "projects").glob(f"*/{session}.jsonl"))
    return found[0] if found else None


def support_of(binary, socket=""):
    """What the app prepares for its sessions, made here for a build that is not installed"""
    binary = str(Path(binary).resolve())
    place = WORK / "support"
    place.mkdir(parents=True, exist_ok=True)
    server = {"command": binary, "args": ["--mcp", "--briefed"]}
    if socket:
        # The app the tools talk to: one started for the bench, with a browser of its own
        server["env"] = {"HATA_SOCKET": socket}
        # Its profile is the tool server's too: what agents are permitted there, not in the person's own Hata
        state = Path(socket).with_name("state.json")
        if state.exists():
            server["env"]["HATA_STATE"] = str(state)
    (place / "agent-mcp.json").write_text(json.dumps({"mcpServers": {"hata": server}}))
    briefing = subprocess.run([binary, "--briefing"], capture_output=True, text=True, timeout=30)
    if briefing.returncode or not briefing.stdout.startswith("# Hata"):
        sys.exit(f"{binary} does not print its briefing: build it from this source")
    (place / "agent-briefing.md").write_text(briefing.stdout)
    return place


def hooks_of(binary):
    """The hooks a session started in the app has: the check after an edit and the outline before a long read"""
    hook = lambda what: [{"type": "command", "command": f"'{binary}' --hook {what}", "timeout": 10}]
    place = WORK / "support-settings.json"
    place.parent.mkdir(parents=True, exist_ok=True)
    place.write_text(json.dumps({"hooks": {"PostToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit", "hooks": hook("edited")}], "PreToolUse": [{"matcher": "Read", "hooks": hook("read")}]}}))
    return place


def hata_binary():
    config = json.loads((SUPPORT / "agent-mcp.json").read_text())
    return config["mcpServers"]["hata"]["command"]


# Orca is not installed by the bench: its app is expected here, unpacked, with the plugin of its skill beside it
ORCA_CLI = Path(os.environ.get("ORCA_CLI", Path.home() / ".cache/hata-bench/orca/app/Orca.app/Contents/Resources/bin/orca"))
ORCA_PLUGIN = Path(os.environ.get("ORCA_PLUGIN", Path.home() / ".cache/hata-bench/browser-ways/orca/plugin"))
PLAYWRIGHT = {"mcpServers": {"playwright": {"command": "npx", "args": ["-y", "@playwright/mcp@0.0.87", "--headless", "--isolated"]}}}


def listening(port):
    return [int(pid) for pid in sh(f"lsof -ti tcp:{port} -sTCP:LISTEN", HERE)[1].split()]


def scrubbed(text):
    """What is published must not name the one who ran it: the home folder and the account are replaced"""
    home = str(Path.home())
    text = text.replace(home, "/Users/USER").replace(home.replace("/", "-"), "-Users-USER")
    # A command shortened for a summary may end inside the home folder's name: "/Users/na…"
    text = re.sub(r"/Users/[^/\s\"]+(?=\u2026|\\u2026)", "/Users/USER", text)
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", lambda m: m.group(0) if m.group(0).endswith(("example.com", "example.org", ".example", "localhost", "anthropic.com", "x.com")) else "USER@EMAIL", text)
    return text.replace(Path.home().name, "USER")


def kept(folder, task, place, session, done, check_output, cost):
    """The evidence of one session, for whoever wants to check a number of the report: what the agent
    said and did, what it changed, what the check answered and what the session cost"""
    folder.mkdir(parents=True, exist_ok=True)
    log = log_of(session)
    if log:
        (folder / "transcript.jsonl").write_text(scrubbed(log.read_text()))
    (folder / "claude.json").write_text(scrubbed(done.stdout))
    (folder / "check.txt").write_text(scrubbed(check_output))
    if cost is not None:
        (folder / "cost.json").write_text(scrubbed(json.dumps(cost, indent=1)))
    # What the session changed in the copy: the text as a patch, files that are not text as they are
    hidden = " ".join(f"':!{name}'" for name in [*task.get("after", {}), ".reply"])
    sh("git add -A", place)
    (folder / "changes.patch").write_text(scrubbed(sh(f"git diff --cached HEAD --no-color -- . {hidden}", place)[1]))
    for name in sh("git diff --cached HEAD --numstat --diff-filter=AM", place)[1].splitlines():
        parts = name.split("\t")
        if len(parts) == 3 and parts[0] == "-" and (place / parts[2]).is_file() and (place / parts[2]).stat().st_size < 5_000_000:
            (folder / "files" / parts[2]).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(place / parts[2], folder / "files" / parts[2])


def run(task, way, model, evidence=None, warm=True):
    # Behind a locked screen the windows of apps come and go: a task done in a Mac app would measure the
    # lock, not the tools. It waits for the person to come back.
    waited = 0
    while task.get("screen") and screen_locked():
        if waited % 1800 == 0:
            print(f"{task['id']} {way}: the screen is locked, and this task is done in a Mac app; waiting for it to be unlocked", flush=True)
        time.sleep(30)
        waited += 30
    place = copy_of(task, way)
    if task.get("port") and listening(task["port"]):
        sys.exit(f"port {task['port']} is taken: the task's server needs it")
    session = str(uuid.uuid4())
    command = ["claude", "-p", task["prompt"], "--output-format", "json", "--session-id", session, "--permission-mode", "acceptEdits", "--strict-mcp-config"]
    allowed = ["Bash", "Read", "Edit", "Write", "Glob", "Grep"]
    if way == "hata":
        command += ["--mcp-config", str(SUPPORT / "agent-mcp.json"), "--append-system-prompt", (SUPPORT / "agent-briefing.md").read_text()]
        command += ["--settings", str(hooks_of(hata_binary()))]
        allowed.append("mcp__hata")
    if way == "playwright":
        config = WORK / "support" / "playwright-mcp.json"
        config.parent.mkdir(parents=True, exist_ok=True)
        config.write_text(json.dumps(PLAYWRIGHT))
        command += ["--mcp-config", str(config)]
        allowed.append("mcp__playwright")
    if way == "aside":
        # Aside's browser through its own MCP server. Only its repl: exec would hand the task to Aside's
        # own agent and model, whose work this bench could neither see nor price.
        config = WORK / "support" / "aside-mcp.json"
        config.parent.mkdir(parents=True, exist_ok=True)
        config.write_text(json.dumps({"mcpServers": {"aside": {"command": str(Path.home() / ".local/bin/aside"), "args": ["mcp"]}}}))
        command += ["--mcp-config", str(config)]
        allowed.append("mcp__aside__repl")
    env = build_env()
    if way == "orca":
        # Orca's browser through its command line, as a session started in Orca has it: the skill Orca
        # installs for agents, the `orca` command on the PATH and the variable Orca sets to name it. The
        # Orca app must be running; its skill is loaded from the plugin Orca ships.
        command += ["--plugin-dir", str(ORCA_PLUGIN)]
        allowed.append("Skill")
        env = {**env, "PATH": f"{ORCA_CLI.parent}{os.pathsep}{env.get('PATH', '')}", "ORCA_CLI_COMMAND": str(ORCA_CLI)}
    command += ["--allowedTools", *allowed]
    if model:
        command += ["--model", model]
    if warm:
        # A one-word session in the same folder with the very flags of the real one. The part of a request
        # that never changes (the tools, the system prompt) is read from the cache at a tenth of the price
        # and written at twice it: without this a way is charged for whether a session like it happened to
        # run within the hour, which a new build of any of the tools undoes for that way alone.
        again = [*command]
        again[2], again[again.index("--session-id") + 1] = "Reply with the single word ok.", str(uuid.uuid4())
        subprocess.run(again, cwd=place, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=600, env=env)
    started = time.time()
    done = subprocess.run(command, cwd=place, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=3600, env=env)
    took = time.time() - started
    # The server the agent started for itself and left: the next session needs the port
    for pid in listening(task["port"]) if task.get("port") else []:
        os.kill(pid, 15)
    try:
        reply = json.loads(done.stdout).get("result", "")
    except ValueError:
        reply = done.stdout
    ok, note = passed(task, place, reply or "")
    tidied(task)
    row = {"task": task["id"], "way": way, "passed": ok, "seconds": round(took), "note": note[-1500:], "warmed": warm}
    # What Claude Code itself says the session cost and used: a number that does not come from Hata
    try:
        said = json.loads(done.stdout)
        usage = said.get("usage", {})
        row["limited"] = bool(said.get("is_error")) and str(said.get("api_error_status")) == "429"
        row.update(dollars=said.get("total_cost_usd"), turns=said.get("num_turns"), api_seconds=round(said.get("duration_api_ms", 0) / 1000),
                   input=usage.get("input_tokens"), cache_write=usage.get("cache_creation_input_tokens"), cache_read=usage.get("cache_read_input_tokens"), output_tokens=usage.get("output_tokens"))
    except ValueError:
        pass
    log, cost = log_of(session), None
    if log:
        code, out = sh(f"'{hata_binary()}' --cost '{log}' --json --project '{place}'", place)
        if code == 0:
            cost = json.loads(out)[0]
            row.update(price=cost["price"], requests=cost["requests"], context=cost["context"], output=cost["output"], log=str(log))
            row["tools"] = {r["what"]: r["calls"] for r in cost["rows"] if r["calls"]}
    if evidence:
        kept(evidence, task, place, session, done, note, cost)
        row["log"] = str(evidence.name)
    return row


def manifest(args, tasks):
    """What was measured and with what: whoever repeats the run needs the same things"""
    said = lambda command, where=HERE: sh(command, where)[1].strip().splitlines()[-1:] or [""]
    binary = Path(hata_binary())
    # The source the measured build of Hata was made from, when it is at hand (HATA_SOURCE): its commit,
    # and whether anything in it was not committed. Without it the build is named by its checksum alone.
    source = os.environ.get("HATA_SOURCE", "")
    return {
        "started": time.strftime("%Y-%m-%d %H:%M:%S %z"),
        "command": "./run.py " + " ".join(scrubbed(a) for a in sys.argv[1:]),
        "model": args.model or "the default of Claude Code",
        "claude_code": said("claude --version")[0],
        "bench_commit": said("git rev-parse HEAD")[0],
        "bench_uncommitted": [line[3:] for line in sh("git status --porcelain", HERE)[1].splitlines()],
        "hata_version": sh(f"'{binary}' --version", HERE)[1].strip().splitlines()[0].split(" — ")[0] if binary.is_file() else "",
        "hata_commit": said("git rev-parse HEAD", source)[0] if source else "",
        "hata_uncommitted": [line[3:] for line in sh("git status --porcelain -- src Cargo.toml Cargo.lock", source)[1].splitlines()] if source else [],
        "hata_binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest() if binary.is_file() else "",
        "playwright_mcp": PLAYWRIGHT["mcpServers"]["playwright"]["args"][1],
        "aside_cli": said(f"'{Path.home()}/.local/bin/aside' --version 2>/dev/null")[0],
        "orca_cli": said(f"'{ORCA_CLI}' --version 2>/dev/null")[0],
        "node": said("node --version")[0],
        "python": platform.python_version(),
        "macos": platform.mac_ver()[0],
        "machine": said("sysctl -n machdep.cpu.brand_string")[0],
        "tasks_file": Path(args.tasks).name,
        "tasks_sha256": hashlib.sha256(Path(args.tasks).read_bytes()).hexdigest(),
        "tasks": [task["id"] for task in tasks],
        "ways": args.ways.split(","),
        "runs": args.runs,
        "price_unit": "one fresh input token; a cache write costs 1.25 (kept 5 minutes) or 2 (an hour), a cache read 0.1, an output token 5",
    }


def verify(tasks):
    """Each task must fail its check before anyone has worked on it, or it proves nothing"""
    bad = 0
    for task in tasks:
        if "check" not in task:
            continue
        place = copy_of(task, "verify")
        ok, note = passed(task, place, "")
        tidied(task)
        print(f"{task['id']:22} {'fails as it should' if not ok else 'DOES NOT FAIL: ' + note[-300:]}", flush=True)
        bad += ok
    return bad


def short(n):
    return f"{n / 1e6:.2f}M" if n >= 1e6 else f"{n / 1e3:.0f}k" if n >= 1e3 else str(int(n))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--only", default="")
    parser.add_argument("--ways", default="plain,hata")
    parser.add_argument("--model", default="")
    parser.add_argument("--binary", default="", help="measure this build of hata, not the installed app")
    parser.add_argument("--socket", default="", help="with --binary: the socket of the app its tools talk to")
    parser.add_argument("--tasks", default=str(HERE / "tasks.json"))
    parser.add_argument("--runs", type=int, default=1, help="do every task this many times each way")
    parser.add_argument("--cold", action="store_true", help="do not warm the prompt cache before each session: what the first session of an hour costs")
    parser.add_argument("--into", default="", help="the folder of the run's evidence; one that exists is continued")
    args = parser.parse_args()
    if args.binary:
        global SUPPORT
        SUPPORT = support_of(args.binary, args.socket)
    tasks = json.loads(Path(args.tasks).read_text())
    if args.only:
        tasks = [task for task in tasks if task["id"] in args.only.split(",")]
    if args.verify:
        sys.exit(verify(tasks))
    # A run keeps its evidence in a folder of its own; given the folder of a run that was cut short, it
    # goes on from where that one stopped
    folder = Path(args.into) if args.into else WORK / "results" / time.strftime("%Y-%m-%d-%H%M%S")
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / "rows.json"
    rows = json.loads(out.read_text()) if out.exists() else []
    if not (folder / "manifest.json").exists():
        (folder / "manifest.json").write_text(json.dumps(manifest(args, tasks), indent=1))
    have = {(row["task"], row["way"], row["run"]) for row in rows}
    for turn in range(args.runs):
        for task in tasks:
            # Which way goes first changes from turn to turn: neither always finds the cache warm
            ways = args.ways.split(",")
            for way in ways[turn % len(ways):] + ways[:turn % len(ways)]:
                if (task["id"], way, turn + 1) in have:
                    continue
                row = run(task, way, args.model, folder / "sessions" / f"{task['id']}__{way}__{turn + 1}", warm=not args.cold)
                # A session the account's limit refused measured nothing: it is waited out and done again
                for _ in range(60):
                    if not row.pop("limited", False):
                        break
                    print(f"{task['id']} {way}: the usage limit; waiting 10 minutes", flush=True)
                    time.sleep(600)
                    row = run(task, way, args.model, folder / "sessions" / f"{task['id']}__{way}__{turn + 1}", warm=not args.cold)
                if row.pop("limited", False):
                    sys.exit("the usage limit did not lift in 10 hours")
                row["run"] = turn + 1
                rows.append(row)
                print(f"{row['task']:22} {way:10} {'ok  ' if row['passed'] else 'FAIL'} {short(row.get('price', 0)):>8} {row.get('requests', 0):4} requests {row['seconds']:5}s  {row['note'][-80:]!r}", flush=True)
                # Kept after every session: a long run that is stopped still leaves what it measured
                out.write_text(json.dumps(rows, indent=1))
    print()
    for way in args.ways.split(","):
        mine = [row for row in rows if row["way"] == way]
        print(f"{way:10} done {sum(row['passed'] for row in mine)}/{len(mine)} · price {short(sum(row.get('price', 0) for row in mine))} · requests {sum(row.get('requests', 0) for row in mine)} · {sum(row['seconds'] for row in mine)}s")
    print(f"\n{folder}")


if __name__ == "__main__":
    main()
