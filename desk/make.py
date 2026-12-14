"""The files a desk task starts with (archives, folders of documents), made anew for every session:
`make.py <task> <folder>`. Run with the bench's own Python (~/.cache/hata-bench/venvs/office).
Everything is drawn from a fixed seed: check.py makes the same things again to know the answers."""
import csv, io, json, random, sys, tarfile, zipfile
from datetime import date, timedelta
from pathlib import Path

WHEN = (2026, 11, 30, 9, 0, 0)
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
said = lambda day: f"{day.day} {MONTHS[day.month - 1]} {day.year}"


def zipped(files, stored=()):
    """A zip of name → bytes, the entries in the order given"""
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            info = zipfile.ZipInfo(name, WHEN)
            info.compress_type = zipfile.ZIP_STORED if name in stored or name.endswith(".bin") else zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    return out.getvalue()


# --- a release whose version must change inside the archive

def release_files():
    rng = random.Random(11)
    files = {
        "VERSION.txt": b"2.3.0\nbuilt 2026-11-30\n",
        "config/app.json": json.dumps({"name": "northwind-orders", "version": "2.3.0", "port": 4310, "features": {"export": True, "dark": True, "beta": False}, "minimum": "2.1.0"}, indent=2).encode() + b"\n",
        "CHANGELOG.md": b"# Changes\n\n## 2.3.0\n- Orders can be exported\n\n## 2.2.4\n- The filter keeps its place\n\n## 2.2.3\n- Faster start\n",
        "README.md": b"# Northwind Orders\n\nUnpack and run `bin/start`. Needs Node 20.\n",
    }
    for n in range(70):
        files[f"lib/mod_{n:02d}.js"] = "".join(f"export const v{n}_{i} = {rng.randint(1, 9999)};\n" for i in range(rng.randint(20, 120))).encode()
    for n in range(40):
        files[f"assets/img-{n:02d}.bin"] = rng.randbytes(rng.randint(2000, 20000))
    for n in range(30):
        files[f"locale/{n:02d}.json"] = json.dumps({f"key{i}": f"text {rng.randint(1, 999)}" for i in range(40)}, indent=1).encode()
    return files


def release(folder):
    (folder / "release.zip").write_bytes(zipped(release_files()))


# --- a month of logs to answer a question from

SERVICES = ["api", "payments", "search", "mailer"]
SAID = ["request served", "cache miss", "retrying upstream", "slow query", "token refreshed", "queue drained", "connection reset by peer", "card declined", "timeout waiting for ledger"]


def logs_files():
    """The files, and the answer: the day payments logged the most ERROR lines, how many, the first one's request"""
    rng = random.Random(23)
    files, most = {}, (0, None, None)
    for day in range(1, 31):
        for service in SERVICES:
            errors = rng.randint(8, 70)
            if (service, day) == ("payments", 17):
                errors = 143
            lines, at, left, first = [], 0, errors, None
            total = rng.randint(1100, 1500)
            # Which lines are the errors, spread over the day
            wrong = set(rng.sample(range(total), errors))
            for n in range(total):
                at += rng.randint(20, 100)
                request = f"req-{rng.getrandbits(24):06x}"
                level = "ERROR" if n in wrong else rng.choice(["INFO", "INFO", "INFO", "DEBUG", "WARN"])
                if level == "ERROR" and first is None:
                    first = request
                lines.append(f"2026-03-{day:02d} {at // 3600 % 24:02d}:{at // 60 % 60:02d}:{at % 60:02d} {level:5} {request} {rng.choice(SAID)}")
            files[f"logs/2026-03-{day:02d}/{service}.log"] = ("\n".join(lines) + "\n").encode()
            if service == "payments" and errors > most[0]:
                most = (errors, f"2026-03-{day:02d}", first)
    return files, most


def logs(folder):
    files, _ = logs_files()
    with tarfile.open(folder / "logs.tar.gz", "w:gz") as tar:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size, info.mtime = len(data), 1764000000
            tar.addfile(info, io.BytesIO(data))


# --- archives inside an archive

def nested_files():
    """year → {name: bytes} of each inner archive"""
    rng = random.Random(31)
    years = {}
    for year in (2024, 2025):
        inner = {"notes/handover.txt": f"Books of {year}, closed by the accountant.\n".encode()}
        for month in range(1, 13):
            out = io.StringIO()
            rows = csv.writer(out, lineterminator="\n")
            rows.writerow(["date", "customer", "amount"])
            for _ in range(rng.randint(30, 50)):
                rows.writerow([f"{year}-{month:02d}-{rng.randint(1, 28):02d}", rng.choice(CUSTOMERS), f"{rng.randint(2000, 900000) / 100:.2f}"])
            inner[f"months/{year}-{month:02d}.csv"] = out.getvalue().encode()
            inner[f"months/{year}-{month:02d}.pdf.bin"] = rng.randbytes(3000)
        years[year] = inner
    return years


def nested(folder):
    years = nested_files()
    (folder / "backups.zip").write_bytes(zipped({"readme.txt": b"One archive per year.\n", **{f"{year}.zip": zipped(inner) for year, inner in years.items()}}, stored=("2024.zip", "2025.zip")))


# --- a project to hand over: what goes into the archive and what stays out

def pack_files():
    rng = random.Random(41)
    files = {"README.md": b"# Tide\n\nA tide table for sailors.\n", ".DS_Store": rng.randbytes(600), "package.json": b'{"name": "tide", "version": "0.9.0"}\n', "dist/bundle.js": rng.randbytes(40000)}
    for n in range(5):
        files[f"docs/{['install', 'usage', 'api', 'faq', 'changes'][n]}.md"] = f"# Part {n}\n\n{'Words. ' * rng.randint(40, 200)}\n".encode()
    for n in range(30):
        files[f"src/{['core', 'ui', 'data'][n % 3]}/file_{n:02d}.js"] = f"export default {rng.randint(1, 9999)};\n".encode() * rng.randint(3, 30)
    files["src/ui/.DS_Store"] = rng.randbytes(600)
    for n in range(300):
        files[f"node_modules/pkg{n % 60:02d}/lib/index_{n:03d}.js"] = b"module.exports = {};\n" * rng.randint(1, 40)
    for n in range(25):
        files[f".git/objects/{n:02x}/{rng.getrandbits(64):016x}"] = rng.randbytes(400)
    return files


def pack(folder):
    for name, data in pack_files().items():
        (folder / "project" / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / "project" / name).write_bytes(data)


# --- three archives, one of them damaged on the way

def damaged_files():
    rng = random.Random(53)
    parts = {}
    for part in "abc":
        files = {}
        for n in range(1, 26):
            files[f"data/batch-{n:02d}.bin"] = rng.randbytes(rng.randint(3000, 9000))
        files["index.txt"] = "".join(f"batch-{n:02d}\n" for n in range(1, 26)).encode()
        parts[part] = files
    return parts


BROKEN = ("b", "data/batch-13.bin")


def damaged(folder):
    for part, files in damaged_files().items():
        data = bytearray(zipped(files))
        if part == BROKEN[0]:
            with zipfile.ZipFile(io.BytesIO(bytes(data))) as z:
                info = z.getinfo(BROKEN[1])
            # Into the middle of the file's own bytes: the archive still lists it, its checksum no longer holds
            start = info.header_offset + 30 + len(info.filename.encode()) + len(info.extra) + info.file_size // 2
            for i in range(8):
                data[start + i] ^= 0xFF
        (folder / f"part-{part}.zip").write_bytes(bytes(data))


# --- a book with a misspelled name

def epub_files(author="Jonh Marlow"):
    rng = random.Random(61)
    page = lambda title, body: f'<?xml version="1.0" encoding="utf-8"?>\n<html xmlns="http://www.w3.org/1999/xhtml"><head><title>{title}</title><link rel="stylesheet" href="style.css"/></head><body>{body}</body></html>\n'.encode()
    chapters = [f"ch{n}.xhtml" for n in range(1, 9)]
    items = "".join(f'<item id="c{n}" href="{name}" media-type="application/xhtml+xml"/>' for n, name in enumerate(chapters, 1))
    spine = "".join(f'<itemref idref="c{n}"/>' for n in range(1, 9))
    files = {
        "mimetype": b"application/epub+zip",
        "META-INF/container.xml": b'<?xml version="1.0"?>\n<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>\n',
        "OEBPS/content.opf": f'<?xml version="1.0" encoding="utf-8"?>\n<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="id">urn:uuid:5e0c1f0a-0b61-4a52-9d0e-6f1c3a2b7d10</dc:identifier><dc:title>The Long Tide</dc:title><dc:creator>{author}</dc:creator><dc:language>en</dc:language></metadata><manifest><item id="t" href="title.xhtml" media-type="application/xhtml+xml"/>{items}<item id="css" href="style.css" media-type="text/css"/><item id="cover" href="cover.png" media-type="image/png"/></manifest><spine><itemref idref="t"/>{spine}</spine></package>\n'.encode(),
        "OEBPS/title.xhtml": page("The Long Tide", f"<h1>The Long Tide</h1><p class=\"by\">by {author}</p>"),
        "OEBPS/style.css": b"body { font-family: serif; } .by { font-style: italic; }\n",
        "OEBPS/cover.png": b"\x89PNG\r\n\x1a\n" + rng.randbytes(9000),
    }
    for n, name in enumerate(chapters, 1):
        files[f"OEBPS/{name}"] = page(f"Chapter {n}", f"<h2>Chapter {n}</h2>" + "".join(f"<p>{'The tide came in and went out again. ' * rng.randint(3, 9)}</p>" for _ in range(rng.randint(8, 20))))
    return files


def epub(folder):
    (folder / "book.epub").write_bytes(zipped(epub_files(), stored=("mimetype",)))


# --- folders of documents

CUSTOMERS = ["Halvorsen Freight AS", "Brightwater Clinics", "Oakline Furniture", "Meridian Labs", "Castell & Rowe", "Northgate Schools", "Pelican Print"]
WORK = [("Design review", 420.0), ("Development, per day", 780.0), ("Hosting, per month", 95.5), ("Support, per hour", 64.0), ("Training session", 350.0), ("Licence, per seat", 18.75)]


def invoices_rows():
    """Number, day, customer, lines (what, how many, price), total"""
    rng = random.Random(71)
    rows = []
    for n in range(14):
        lines = [(what, rng.randint(1, 12), price) for what, price in rng.sample(WORK, rng.randint(2, 5))]
        rows.append((f"INV-2026-{rng.randint(100, 999)}-{n:02d}", date(2026, 1, 5) + timedelta(days=rng.randint(0, 300)), rng.choice(CUSTOMERS), lines, round(sum(q * p for _, q, p in lines), 2)))
    return rows


def invoices(folder):
    import docx
    rng = random.Random(72)
    (folder / "invoices").mkdir()
    rows = invoices_rows()
    order = list(range(len(rows)))
    rng.shuffle(order)
    for place, n in enumerate(order, 1):
        number, day, customer, lines, total = rows[n]
        doc = docx.Document()
        doc.add_heading(f"Invoice {number}", level=1)
        doc.add_paragraph("Tidewater Studio Ltd · 14 Quay Street · VAT GB 219 4471 03")
        doc.add_paragraph(f"Date: {said(day)}")
        doc.add_paragraph(f"Bill to: {customer}")
        table = doc.add_table(rows=1, cols=4)
        for cell, text in zip(table.rows[0].cells, ["Description", "Quantity", "Unit price", "Amount"]):
            cell.text = text
        for what, many, price in lines:
            for cell, text in zip(table.add_row().cells, [what, str(many), f"{price:,.2f}", f"{many * price:,.2f}"]):
                cell.text = text
        doc.add_paragraph(f"Total due: {total:,.2f} EUR")
        doc.add_paragraph("Payment within 30 days of the date above.")
        doc.save(folder / "invoices" / f"document ({place}).docx")


def rename_rows():
    rng = random.Random(81)
    days = rng.sample(range(0, 300), 12)
    return [(date(2026, 1, 3) + timedelta(days=d), rng.choice(CUSTOMERS)) for d in days]


def rename(folder):
    import docx
    (folder / "letters").mkdir()
    for n, (day, sender) in enumerate(rename_rows(), 1):
        doc = docx.Document()
        doc.add_paragraph(sender)
        doc.add_paragraph(f"Date: {said(day)}")
        doc.add_paragraph("To: Tidewater Studio Ltd")
        doc.add_paragraph(f"Subject: {['Delivery schedule', 'Outstanding balance', 'Change of address', 'Renewal'][n % 4]}")
        doc.add_paragraph("Dear Sir or Madam, " + "we write about the matter above. " * 12)
        doc.add_paragraph(f"Yours faithfully, for {sender}")
        doc.save(folder / "letters" / f"scan_{n:04d}.docx")


TERMS = ["0.1% per day", "0.5% per week", "5% per day", "0.05% per day", "1% per month", "0.5% per month", "2% per week", "0.25% per day"]
SIGNERS = ["Ingrid Solheim", "Tomas Berg", "Aisha Karim", "Peter Lang", "Maria Conti", "Dev Patel", "Sofia Lindqvist", "Hugo Brandt"]
FOUND = {"file": "doc-17.docx", "signer": "Ingrid Solheim", "until": date(2027, 6, 30)}


def find(folder):
    import docx, openpyxl
    from pptx import Presentation
    rng = random.Random(91)
    (folder / "contracts").mkdir()
    others = [s for s in SIGNERS if s != FOUND["signer"]]
    for n in range(1, 25):
        name = f"doc-{n:02d}"
        penalty, signer, until = rng.choice(TERMS), rng.choice(others), date(2026, 12, 31) + timedelta(days=30 * rng.randint(1, 30))
        supplier = rng.choice(CUSTOMERS)
        if f"{name}.docx" == FOUND["file"]:
            penalty, signer, until = "0.5% per day", FOUND["signer"], FOUND["until"]
        if n % 6 == 0:
            deck = Presentation()
            for title, body in [(f"Supply agreement with {supplier}", "Summary for the board"), ("Terms", f"Late delivery: a penalty of {penalty} of the order value.\nRuns until {said(until)}."), ("Signatures", f"For the supplier: {signer}")]:
                slide = deck.slides.add_slide(deck.slide_layouts[1])
                slide.shapes.title.text, slide.placeholders[1].text = title, body
            deck.save(folder / "contracts" / f"{name}.pptx")
        elif n % 6 == 3:
            book = openpyxl.Workbook()
            sheet = book.active
            sheet.title = "Terms"
            for row in [("Supplier", supplier), ("Late-delivery penalty", penalty), ("Runs until", said(until)), ("Signed for the supplier by", signer)]:
                sheet.append(row)
            book.save(folder / "contracts" / f"{name}.xlsx")
        else:
            doc = docx.Document()
            doc.add_heading(f"Supply agreement {n:02d}", level=1)
            doc.add_paragraph(f"Between Tidewater Studio Ltd (the buyer) and {supplier} (the supplier).")
            for clause in range(1, 9):
                doc.add_paragraph(f"{clause}. " + "The parties agree to the ordinary terms of trade. " * rng.randint(2, 6))
            doc.add_paragraph(f"9. Late delivery. For every delay the supplier pays a penalty of {penalty} of the value of the order.")
            doc.add_paragraph(f"10. Term. This agreement runs until {said(until)}.")
            doc.add_paragraph(f"Signed for the supplier: {signer}")
            doc.add_paragraph("Signed for the buyer: Eleanor Whitby")
            doc.save(folder / "contracts" / f"{name}.docx")


PRICES = [("Kestrel 40 Backpack", 184.5, 199.0), ("Summit Stove", 79.9, 79.9), ("Headlamp 300", 34.25, 36.5), ("Down Jacket", 249.0, 265.0), ("Trail Socks", 12.0, 12.0), ("Ridge Tent 2", 410.0, 389.0)]


def sync(folder):
    """The price list is new; the offer and the deck still carry the old prices"""
    import docx, openpyxl
    from pptx import Presentation
    from pptx.util import Inches
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.title = "Prices"
    sheet.append(["Product", "Price, EUR"])
    for name, _, new in PRICES:
        sheet.append([name, new])
    book.save(folder / "prices.xlsx")
    doc = docx.Document()
    doc.add_heading("Offer for Northgate Schools", level=1)
    doc.add_paragraph("Thank you for your enquiry. Our prices per item, in EUR, without VAT:")
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text, table.rows[0].cells[1].text = "Product", "Price"
    for name, old, _ in PRICES:
        cells = table.add_row().cells
        cells[0].text, cells[1].text = name, f"{old:,.2f}"
    doc.add_paragraph("The offer holds for 30 days. Delivery within two weeks of the order.")
    doc.save(folder / "offer.docx")
    deck = Presentation()
    first = deck.slides.add_slide(deck.slide_layouts[0])
    first.shapes.title.text = "Winter range"
    slide = deck.slides.add_slide(deck.slide_layouts[5])
    slide.shapes.title.text = "Prices"
    shape = slide.shapes.add_table(len(PRICES) + 1, 2, Inches(1), Inches(1.5), Inches(8), Inches(4))
    shape.table.cell(0, 0).text, shape.table.cell(0, 1).text = "Product", "Price, EUR"
    for row, (name, old, _) in enumerate(PRICES, 1):
        shape.table.cell(row, 0).text, shape.table.cell(row, 1).text = name, f"{old:,.2f}"
    deck.save(folder / "deck.pptx")


if __name__ == "__main__":
    globals()[sys.argv[1]](Path(sys.argv[2]))
