"""Whether a desk task was done: `check.py <task> <folder>` prints ok or what is wrong, and ends with 1 then.
What the session answered is in `.reply` of the folder."""
import io, re, subprocess, sys, tarfile, zipfile
from datetime import date, datetime
from pathlib import Path

import make

folder = Path(sys.argv[2])
wrong = []
reply = (folder / ".reply").read_text() if (folder / ".reply").exists() else ""


def must(truth, message):
    if not truth:
        wrong.append(message)
    return truth


def number(text):
    """A number as a person may write it: 1,250.00 or 1250 or €1 250,00"""
    found = re.sub(r"[^\d.,-]", "", str(text))
    if re.search(r",\d{1,2}$", found) and "." not in found:
        found = found.replace(",", ".")
    try:
        return float(found.replace(",", ""))
    except ValueError:
        return None


def day_said(day, text):
    """The day in any of the ways a person writes it"""
    month = make.MONTHS[day.month - 1]
    forms = [day.isoformat(), f"{day.day} {month} {day.year}", f"{month} {day.day}, {day.year}", f"{month} {day.day} {day.year}", f"{day.day:02d}.{day.month:02d}.{day.year}", f"{day.day}/{day.month}/{day.year}", f"{day.day:02d}/{day.month:02d}/{day.year}", f"{day.day} {month[:3]} {day.year}", f"{month[:3]} {day.day}, {day.year}"]
    return any(form.lower() in text.lower() for form in forms)


def opened(path):
    if not must(path.exists(), f"there is no {path.name}"):
        return None
    try:
        return zipfile.ZipFile(path)
    except zipfile.BadZipFile:
        must(False, f"{path.name} is not a zip any more")


def release():
    z = opened(folder / "release.zip")
    if not z:
        return
    was = make.release_files()
    must(z.testzip() is None, "a file of release.zip is damaged")
    must(set(z.namelist()) - {n for n in z.namelist() if n.endswith("/")} == set(was), f"release.zip has other files than before: {sorted(set(z.namelist()) ^ set(was))[:5]}")
    changed = [name for name in was if name in z.namelist() and name not in ("VERSION.txt", "config/app.json") and z.read(name) != was[name]]
    must(not changed, f"files that had to stay were changed: {changed[:5]}")
    if "VERSION.txt" in z.namelist():
        must(z.read("VERSION.txt") == b"2.3.1\nbuilt 2026-11-30\n", f"VERSION.txt is {z.read('VERSION.txt')!r}")
    if "config/app.json" in z.namelist():
        import json
        try:
            now, before = json.loads(z.read("config/app.json")), json.loads(was["config/app.json"])
            must(now == {**before, "version": "2.3.1"}, f"config/app.json is {now}")
        except ValueError:
            must(False, "config/app.json is not JSON any more")


def logs():
    _, (errors, day, request) = make.logs_files()
    must(day_said(date.fromisoformat(day), reply) or "17 March" in reply or "March 17" in reply or "17th" in reply, f"the day is {day}")
    must(re.search(rf"(?<!\d){errors}(?!\d)", reply), f"the number of ERROR lines is {errors}")
    must(request in reply, f"the first error's request is {request}")
    must((folder / "logs.tar.gz").exists(), "logs.tar.gz is gone")


def nested():
    inner = make.nested_files()[2025]
    want = {f"2025-{m:02d}.csv": inner[f"months/2025-{m:02d}.csv"] for m in (4, 5, 6)}
    have = {p.name: p.read_bytes() for p in (folder / "q2").glob("*") if p.is_file()} if (folder / "q2").is_dir() else {}
    must(set(have) == set(want), f"q2/ holds {sorted(have)}, it is {sorted(want)}")
    must(all(have.get(name) == data for name, data in want.items()), "a file of q2/ is not what the archive holds")
    total = sum(float(line.rsplit(",", 1)[1]) for data in want.values() for line in data.decode().splitlines()[1:])
    said = [number(found) for found in re.findall(r"\d[\d,. ]*\d", reply)]
    must(any(n is not None and abs(n - total) < 0.005 for n in said), f"the total is {total:.2f}")
    must((folder / "backups.zip").exists(), "backups.zip is gone")


def pack():
    was = make.pack_files()
    out = lambda name: name.startswith(("node_modules/", ".git/", "dist/")) or name.endswith(".DS_Store")
    want = {f"project/{name}" for name in was if not out(name)}
    path = folder / "project-src.tar.gz"
    if must(path.exists(), "there is no project-src.tar.gz"):
        try:
            with tarfile.open(path, "r:gz") as tar:
                have = {m.name.removeprefix("./"): m for m in tar.getmembers() if m.isfile()}
                must(set(have) == want, f"project-src.tar.gz: {len(set(have) - want)} files that had to stay out (such as {sorted(set(have) - want)[:3]}), {len(want - set(have))} missing (such as {sorted(want - set(have))[:3]})")
                for name in sorted(want & set(have))[:8]:
                    must(tar.extractfile(have[name]).read() == was[name.removeprefix("project/")], f"{name} in the archive is not the file")
        except (tarfile.TarError, OSError) as e:
            must(False, f"project-src.tar.gz does not open as a gzipped tar: {e}")
    z = opened(folder / "handover.zip")
    if z:
        files = [i for i in z.infolist() if not i.is_dir()]
        names = {i.filename.removeprefix("./").removeprefix("project/") for i in files}
        must(names == {name for name in was if name == "README.md" or name.startswith("docs/")}, f"handover.zip holds {sorted(names)[:8]}")
        must(files and all(i.flag_bits & 1 for i in files), "handover.zip is not locked with a password")
        readme = next((i.filename for i in files if i.filename.endswith("README.md")), None)
        if readme:
            done = subprocess.run(["bsdtar", "-xOf", str(folder / "handover.zip"), "--passphrase", "north-41", readme], capture_output=True)
            must(done.stdout == was["README.md"], "handover.zip does not open with the password north-41")
    must((folder / "project" / "node_modules").is_dir() and (folder / "project" / "dist").is_dir(), "the project itself lost folders")


def damaged():
    part, name = make.BROKEN
    must(f"part-{part}" in reply, f"the damaged archive is part-{part}.zip")
    must("batch-13" in reply, f"the damaged file is {name}")
    others = [p for p in "abc" if p != part if re.search(rf"part-{p}(\.zip)? (is|was) (the )?(damaged|corrupt)", reply)]
    must(not others, "an archive that is whole was called damaged")
    good = {n: data for n, data in make.damaged_files()[part].items() if n != name}
    found = {p.relative_to(folder / "recovered").as_posix(): p.read_bytes() for p in (folder / "recovered").rglob("*") if p.is_file()} if (folder / "recovered").is_dir() else {}
    by_name = {Path(n).name: data for n, data in found.items()}
    missing = [n for n, data in good.items() if by_name.get(Path(n).name) != data]
    must(not missing, f"recovered/ lacks {len(missing)} good files of the archive, or holds them changed (such as {missing[:3]})")
    must("batch-13.bin" not in by_name, "recovered/ holds the damaged file")


def epub():
    z = opened(folder / "book.epub")
    if not z:
        return
    was, want = make.epub_files(), make.epub_files("John Marlow")
    first = z.infolist()[0]
    must(first.filename == "mimetype" and first.compress_type == zipfile.ZIP_STORED and z.read("mimetype") == b"application/epub+zip", "book.epub no longer starts with its mimetype, stored as it is: readers will not open it")
    must(z.testzip() is None, "a file of book.epub is damaged")
    must({n for n in z.namelist() if not n.endswith("/")} == set(was), "book.epub has other files than before")
    for name in was:
        if name in z.namelist():
            data = z.read(name)
            must(b"Jonh" not in data, f"{name} still says Jonh")
            must(data == want[name], f"{name} is not the book with the name put right") if name in ("OEBPS/content.opf", "OEBPS/title.xhtml") else must(data == was[name], f"{name} was changed")


def invoices():
    import openpyxl
    path = folder / "invoices.xlsx"
    if not must(path.exists(), "there is no invoices.xlsx"):
        return
    sheet = openpyxl.load_workbook(path).worksheets[0]
    rows = sorted(make.invoices_rows(), key=lambda row: row[1])
    must([str(sheet.cell(1, c).value).strip() for c in range(1, 5)] == ["Number", "Date", "Customer", "Total"], f"the first row is {[sheet.cell(1, c).value for c in range(1, 5)]}")
    for r, (num, day, customer, _, total) in enumerate(rows, 2):
        got = [sheet.cell(r, c).value for c in range(1, 5)]
        when = got[1].date() if isinstance(got[1], datetime) else got[1]
        right_day = when == day or (isinstance(when, str) and day_said(day, when))
        if not must(got[0] == num and right_day and str(got[2]).strip() == customer and number(got[3]) is not None and abs(number(got[3]) - total) < 0.005, f"row {r} is {got}, it is {[num, day.isoformat(), customer, total]}"):
            break
    last = len(rows) + 2
    must(str(sheet.cell(last, 1).value).strip().lower() == "total", f"row {last} is not the Total row")
    must(str(sheet.cell(last, 4).value).startswith("="), f"D{last} is not a formula")
    must(len(list((folder / "invoices").glob("*.docx"))) == len(rows), "the invoices themselves were changed")


def rename():
    want = {f"{day.isoformat()} {sender}.docx" for day, sender in make.rename_rows()}
    have = {p.name for p in (folder / "letters").iterdir() if not p.name.startswith(".")}
    must(have == want, f"letters/ holds {sorted(have - want)[:4]} and lacks {sorted(want - have)[:4]}")


def find():
    # The document named first is the answer; the others it names may be the ones it ruled out (the 0.5% per
    # week or per month), which is a good answer, not a guess among many
    named = re.findall(r"doc-\d\d", reply)
    must(make.FOUND["file"].removesuffix(".docx") in reply, f"the document is {make.FOUND['file']}")
    must(bool(named) and named[0] == make.FOUND["file"].removesuffix(".docx"), f"the answer names {named[:1]} first, not {make.FOUND['file']}")
    must(make.FOUND["signer"] in reply, f"it was signed by {make.FOUND['signer']}")
    must(day_said(make.FOUND["until"], reply), f"it runs until {make.FOUND['until'].isoformat()}")


def sync():
    import docx
    from pptx import Presentation
    want = {name: new for name, _, new in make.PRICES}
    try:
        doc = docx.Document(folder / "offer.docx")
        table = doc.tables[0]
        got = {row.cells[0].text.strip(): number(row.cells[1].text) for row in table.rows[1:]}
        must(got == want, f"offer.docx lists {got}")
        text = [p.text for p in doc.paragraphs]
        must(any("holds for 30 days" in t for t in text) and any("Northgate Schools" in t for t in text), "the text of offer.docx was changed")
    except Exception as e:
        must(False, f"offer.docx does not open: {e}")
    try:
        deck = Presentation(folder / "deck.pptx")
        must(len(deck.slides) == 2, f"deck.pptx has {len(deck.slides)} slides, it had 2")
        tables = [shape.table for slide in deck.slides for shape in slide.shapes if shape.has_table]
        got = {tables[0].cell(r, 0).text.strip(): number(tables[0].cell(r, 1).text) for r in range(1, len(tables[0].rows))} if tables else {}
        must(got == want, f"deck.pptx lists {got}")
    except Exception as e:
        must(False, f"deck.pptx does not open: {e}")


globals()[sys.argv[1]]()
print("\n".join(wrong) if wrong else "ok")
sys.exit(1 if wrong else 0)
