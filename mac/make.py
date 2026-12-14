"""The files a task in a Mac app starts with: `make.py <task> <folder>`. Run with the bench's own Python
(~/.cache/hata-bench/venvs/office).

A document of Numbers is kept in files/: only Numbers itself can write one. `make.py fixtures` makes it
again, through the app, from what is written here."""
import csv, random, shutil, subprocess, sys, tempfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
CUSTOMERS = ["Halvorsen Freight AS", "Brightwater Clinics", "Oakline Furniture", "Meridian Labs", "Castell & Rowe", "Northgate Schools", "Pelican Print"]
HEAD = ["Order", "Customer", "Units", "Total"]


def orders_rows():
    rng = random.Random(107)
    return [(f"A-{1001 + n}", rng.choice(CUSTOMERS), rng.randint(1, 60), round(rng.randint(2000, 400000) / 100, 2)) for n in range(24)]


def largest():
    """The customer whose orders come to the most, and that sum"""
    sums = defaultdict(float)
    for _, customer, _, total in orders_rows():
        sums[customer] += total
    return max(sums.items(), key=lambda pair: pair[1])


def numbers(folder):
    shutil.copy(HERE / "files/orders.numbers", folder / "orders.numbers")


def fixtures(folder):
    work = Path(tempfile.mkdtemp())
    with open(work / "orders.csv", "w", newline="") as out:
        rows = csv.writer(out)
        rows.writerow(HEAD)
        rows.writerows(orders_rows())
    target = HERE / "files/orders.numbers"
    target.parent.mkdir(exist_ok=True)
    target.unlink(missing_ok=True)
    script = f'''tell application "Numbers"
    set doc to open POSIX file "{work / "orders.csv"}"
    delay 2
    save doc in POSIX file "{target}"
    close doc saving no
end tell'''
    done = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=180)
    if done.returncode or not target.exists():
        sys.exit(f"Numbers did not make {target}: {done.stderr}")


if __name__ == "__main__":
    globals()[sys.argv[1]](Path(sys.argv[2]) if len(sys.argv) > 2 else HERE)
