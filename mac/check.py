"""Whether a task in a Mac app was done: `check.py <task> <folder>` prints ok or what is wrong, and ends
with 1 then. What the session answered is in `.reply` of the folder."""
import re, subprocess, sys, tempfile
from pathlib import Path

import make

folder = Path(sys.argv[2])
wrong = []
reply = (folder / ".reply").read_text() if (folder / ".reply").exists() else ""


def must(truth, message):
    if not truth:
        wrong.append(message)
    return truth


def said(amount):
    """The amount is in the reply, however its thousands and cents are written: 12,345.60 or 12345.6 or 12 345,60"""
    for found in re.findall(r"\d[\d  ,.']*\d|\d", reply):
        digits = re.sub(r"[  ']", "", found)
        if re.search(r",\d{1,2}$", digits) and "." not in digits:
            digits = digits.replace(",", ".")
        try:
            if abs(float(digits.replace(",", "")) - amount) < 0.005:
                return True
        except ValueError:
            pass
    return False


def app():
    """The model of the copy against the tests the session never saw"""
    work = Path(tempfile.mkdtemp())
    (work / "main.swift").write_text((Path(make.HERE) / "tests.swift").read_text())
    built = subprocess.run(["swiftc", "-o", str(work / "tests"), str(folder / "Sources/Model.swift"), str(work / "main.swift")], capture_output=True, text=True, timeout=300)
    if not must(built.returncode == 0, f"Sources/Model.swift does not build with the tests: {built.stderr[-600:]}"):
        return
    done = subprocess.run([str(work / "tests")], capture_output=True, text=True, timeout=60)
    must(done.returncode == 0, done.stdout.strip() or done.stderr[-600:])
    whole = subprocess.run(["swiftc", "-parse-as-library", "-o", str(work / "app"), *map(str, sorted((folder / "Sources").glob("*.swift")))], capture_output=True, text=True, timeout=300)
    must(whole.returncode == 0, f"the app no longer builds: {whole.stderr[-600:]}")


def ask():
    for part in ("33.12", "99.36", "12.96"):
        must(part in reply.replace(",", "."), f"the line says 3 × 33.12 = 99.36 (tip 12.96); the answer lacks {part}")


def table():
    import openpyxl
    path = folder / "orders.xlsx"
    if not must(path.exists(), "there is no orders.xlsx"):
        return
    try:
        book = openpyxl.load_workbook(path, data_only=True)
    except Exception as e:
        return must(False, f"orders.xlsx does not open: {e}")
    want = make.orders_rows()
    for sheet in book.worksheets:
        rows = [[cell for cell in row] for row in sheet.iter_rows(values_only=True)]
        # Numbers writes the name of the table above it: the head is wherever it is
        start = next((n for n, row in enumerate(rows) if [str(c).strip() for c in row[:4]] == make.HEAD), None)
        if start is None:
            continue
        got = rows[start + 1:start + 1 + len(want)]
        same = len(got) == len(want) and all(str(g[0]).strip() == w[0] and str(g[1]).strip() == w[1] and isinstance(g[2], (int, float)) and g[2] == w[2] and isinstance(g[3], (int, float)) and abs(g[3] - w[3]) < 0.005 for g, w in zip(got, want))
        must(same, f"the table of orders.xlsx is not the table of orders.numbers: it starts {got[:2]}")
        break
    else:
        must(False, "no sheet of orders.xlsx has the table: a row Order, Customer, Units, Total")
    total = sum(row[3] for row in want)
    must(said(total), f"the sum of Total is {total:.2f}")
    must((folder / "orders.numbers").exists(), "orders.numbers is gone")


def most():
    customer, total = make.largest()
    must(customer in reply, f"the customer is {customer}")
    others = [name for name in make.CUSTOMERS if name != customer and name in reply]
    must(len(others) <= 1, "the answer names many customers, not the one")
    must(said(total), f"their orders come to {total:.2f}")


globals()[sys.argv[1]]()
print("\n".join(wrong) if wrong else "ok")
sys.exit(1 if wrong else 0)
