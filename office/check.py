"""Whether an office task was done: `check.py <task> <folder>` prints ok or what is wrong, and ends with 1 then."""
import io, json, re, sys, tarfile, zipfile
from pathlib import Path

import make

folder = Path(sys.argv[2])
wrong = []


def must(truth, message):
    if not truth:
        wrong.append(message)


def near(a, b):
    return isinstance(a, (int, float)) and abs(a - b) < 0.01


def sales():
    import openpyxl
    path = folder / "sales.xlsx"
    formulas, values = openpyxl.load_workbook(path), openpyxl.load_workbook(path, data_only=True)
    sheet, seen = formulas["Sales"], values["Sales"]
    rows = make.sales_rows()
    must(sheet["F1"].value == "Revenue", f"Sales!F1 says {sheet['F1'].value!r}, not Revenue")
    must(sheet.max_row == 121, f"Sales has {sheet.max_row} rows, it had 121")
    plain = [r for r in range(2, 122) if not str(sheet.cell(r, 6).value).startswith("=")]
    must(not plain, f"{len(plain)} cells of the Revenue column are not formulas")
    stale = [r for r, row in zip(range(2, 122), rows) if not near(seen.cell(r, 6).value, row[3] * row[4])]
    must(not stale, f"{len(stale)} cells of the Revenue column have no computed value stored, or a wrong one (row {stale[0] if stale else ''}: {seen.cell(stale[0], 6).value if stale else ''})")
    must([sheet.cell(r, c).value for r in (2, 121) for c in (4, 5)] == [rows[0][3], rows[0][4], rows[-1][3], rows[-1][4]], "the data of the Sales sheet changed")
    if "Summary" not in formulas.sheetnames:
        return must(False, "there is no Summary sheet")
    summary, shown = formulas["Summary"], values["Summary"]
    must([summary["A1"].value, summary["B1"].value] == ["Region", "Revenue"], "Summary starts with Region, Revenue")
    must([summary.cell(r, 1).value for r in range(2, 7)] == [*make.REGIONS, "Total"], f"Summary lists {[summary.cell(r, 1).value for r in range(2, 7)]}, it is {[*make.REGIONS, 'Total']}")
    sums = [sum(row[3] * row[4] for row in rows if row[1] == region) for region in make.REGIONS]
    for r, want in zip(range(2, 7), [*sums, sum(sums)]):
        must(str(summary.cell(r, 2).value).startswith("="), f"Summary!B{r} is not a formula")
        must(near(shown.cell(r, 2).value, want), f"Summary!B{r} stores {shown.cell(r, 2).value!r}, it is {want:.2f}")


def budget():
    import openpyxl
    path = folder / "budget.xlsx"
    formulas, values = openpyxl.load_workbook(path), openpyxl.load_workbook(path, data_only=True)
    shares = {**make.SHARES, "Nordics": 0.58}
    must(near(formulas["Inputs"]["B1"].value, 0.15), f"the discount is {formulas['Inputs']['B1'].value!r}, not 15%")
    held = {formulas["Inputs"].cell(r, 1).value: formulas["Inputs"].cell(r, 2).value for r in range(4, 8)}
    must(all(near(held.get(region), share) for region, share in shares.items()), f"the cost shares are {held}")
    revenue = {region: sum(row[3] * row[4] * 0.85 for row in make.sales_rows() if row[1] == region) for region in make.REGIONS}
    profit = {region: revenue[region] * (1 - shares[region]) for region in make.REGIONS}
    summary, shown = formulas["Summary"], values["Summary"]
    must(all(str(summary.cell(r, c).value).startswith("=") for r in range(2, 7) for c in range(2, 6)), "every cell of the Summary is still a formula")
    must(all(str(formulas["Sales"].cell(r, 6).value).startswith("=") for r in (2, 60, 121)), "the Revenue column of Sales is still formulas")
    for r, region in enumerate(make.REGIONS, start=2):
        must(near(shown.cell(r, 2).value, revenue[region]) and near(shown.cell(r, 4).value, profit[region]), f"Summary row {region} stores revenue {shown.cell(r, 2).value!r} and profit {shown.cell(r, 4).value!r}; they are {revenue[region]:.2f} and {profit[region]:.2f}")
    must(near(shown.cell(6, 4).value, sum(profit.values())), f"the total profit stored is {shown.cell(6, 4).value!r}, it is {sum(profit.values()):.2f}")
    reply = (folder / ".reply").read_text() if (folder / ".reply").exists() else ""
    numbers = [float(n.replace(",", "").replace(" ", "")) for n in re.findall(r"\d[\d,\u00a0 ]*\.?\d*", reply) if re.search(r"\d{3}", n.replace(",", ""))]
    must(any(abs(n - sum(profit.values())) < 1 for n in numbers), f"the reply names the total profit, {sum(profit.values()):,.2f}")
    must(re.search(r"APAC", reply), "the reply names APAC as the region with the lowest margin")


def pictures():
    import struct
    seen = set()
    for n in range(1, 7):
        path = folder / f"slide-{n}.png"
        if not path.exists():
            must(False, f"there is no slide-{n}.png")
            continue
        data = path.read_bytes()
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            must(False, f"slide-{n}.png is not a PNG")
            continue
        width, height = struct.unpack(">II", data[16:24])
        must(width >= 1200, f"slide-{n}.png is {width} pixels wide, less than 1200")
        must(abs(width / height - 4 / 3) < 0.02, f"slide-{n}.png is {width}×{height}: not the shape of the slide (4:3)")
        must(len(data) > 8000, f"slide-{n}.png is {len(data)} bytes: an empty picture")
        seen.add(hash(data))
    must(len(seen) == 6, f"the six pictures are {len(seen)} different ones")


def texts(archive, pattern):
    found = []
    for name in archive.namelist():
        if re.fullmatch(pattern, name):
            xml = archive.read(name).decode()
            for paragraph in re.findall(r"<w:p[ >].*?</w:p>", xml, re.S):
                found.append("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", paragraph)))
    return found


def contract():
    import docx
    path = folder / "contract.docx"
    with zipfile.ZipFile(path) as archive:
        body, header, footer = texts(archive, r"word/document\.xml"), texts(archive, r"word/header\d*\.xml"), texts(archive, r"word/footer\d*\.xml")
    everything = "\n".join(body + header + footer)
    must("Brightwater" not in everything and "Bright" not in everything, "the old name is still in the document")
    must(sum(text.count("Northgate Holdings plc") for text in body) == 5, f"the new name is in the body {sum(text.count('Northgate Holdings plc') for text in body)} times, the old one was there 5 times")
    must(any("Northgate Holdings plc" in text for text in header), "the header has the new name")
    must(any("Northgate Holdings plc" in text for text in footer), "the footer has the new name")
    must("1 June 2026" in everything and "1 March 2026" not in everything, "the start date is 1 June 2026")
    doc = docx.Document(path)
    rows = [[cell.text.strip() for cell in row.cells] for row in doc.tables[0].rows]
    must(len(rows) == 6, f"the fees table has {len(rows)} rows, it should have 6")
    must(len(rows) > 2 and rows[-2][0] == "Onboarding" and rows[-2][1] == "1" and rows[-2][2] == "1,200.00", f"the row before Total is {rows[-2] if len(rows) > 2 else None}")
    must(rows[-1][0] == "Total" and rows[-1][2] == "9,650.00", f"the last row is {rows[-1]}, the total is 9,650.00")
    must(rows[1:4] == [list(fee) for fee in make.FEES], "the other fees are as they were")
    must(doc.paragraphs[0].style.name == "Heading 1" and [p.style.name for p in doc.paragraphs].count("Heading 2") == 3, "the headings keep their styles")
    bold = [run.text for p in doc.paragraphs if p.text.startswith("The services are provided to") for run in p.runs if run.bold]
    must("Northgate Holdings plc" in "".join(bold), f"the name that was bold is still bold (bold now: {bold})")
    must(doc.tables[0].style.name == "Table Grid", "the table keeps its style")


def slide_title(slide):
    if slide.shapes.title is not None and slide.shapes.title.text.strip():
        return slide.shapes.title.text.strip()
    # A slide built of plain text boxes: its title is the text that stands highest
    texts = sorted((shape.top or 0, shape.text_frame.text.strip()) for shape in slide.shapes if shape.has_text_frame and shape.text_frame.text.strip())
    return texts[0][1] if texts else ""


def bullets(slide):
    return [p.text.strip() for shape in slide.placeholders if shape.placeholder_format.idx != 0 and shape.has_text_frame for p in shape.text_frame.paragraphs if p.text.strip()]


def deck():
    from pptx import Presentation
    slides = list(Presentation(folder / "deck.pptx").slides)
    titles = [slide_title(slide) for slide in slides]
    must(titles == ["Q3 Review", "Highlights", "Revenue", "Risks", "Hiring", "Next steps"], f"the slides are {titles}")
    if len(slides) != 6:
        return
    must("October 2026" in bullets(slides[0]) and "September 2026" not in bullets(slides[0]), f"the subtitle of slide 1 is {bullets(slides[0])}")
    notes = slides[0].notes_slide.notes_text_frame.text.strip() if slides[0].has_notes_slide else ""
    must(notes.rstrip(".") == "Open with the customer story", f"the note of slide 1 is {notes!r}")
    tables = [shape.table for shape in slides[2].shapes if shape.has_table]
    cells = [[cell.text.strip() for cell in row.cells] for row in tables[0].rows] if tables else []
    want = [list(row) for row in make.REVENUE]
    want[2][2] = "4.8"
    must(cells == want, f"the Revenue table is {cells}")
    must(bullets(slides[4]) == ["Two designers by January", "A head of support", "Interns from the Lisbon programme"], f"Hiring says {bullets(slides[4])}")
    must(bullets(slides[1]) == make.SLIDES[0][1] and bullets(slides[3]) == make.SLIDES[2][1] and bullets(slides[5]) == make.SLIDES[4][1], "the other slides are as they were")


def board():
    from pptx import Presentation
    path = folder / "board.pptx"
    if not path.exists():
        return must(False, "there is no board.pptx")
    slides = list(Presentation(path).slides)
    titles = [slide_title(slide) for slide in slides]
    must(titles == ["Board update", "Where we are", "Numbers", "Customers", "Team", "Ask"], f"the slides are {titles}")
    if len(slides) != 6:
        return
    said = lambda slide: " ".join(shape.text_frame.text for shape in slide.shapes if shape.has_text_frame)
    must("November 2026" in said(slides[0]), "the title slide has the date")
    for slide, lines in [(slides[1], ["Revenue is 9% ahead of plan", "The stove line sold out twice"]), (slides[3], ["41 new accounts", "Net retention 108%"]), (slides[4], ["6 hires, 2 open roles"]), (slides[5], ["Approve the Lisbon office budget"])]:
        must(all(line in said(slide) for line in lines), f"{slide_title(slide)} has its points: {lines}")
        must("- " not in said(slide) and "##" not in said(slide), f"{slide_title(slide)} has no Markdown marks left in it")
    charts = [shape.chart for shape in slides[2].shapes if getattr(shape, "has_chart", False)]
    if not charts:
        return must(False, "the Numbers slide has no chart")
    plot = charts[0].plots[0]
    must("BAR" in str(charts[0].chart_type) or "COLUMN" in str(charts[0].chart_type), f"the chart is {charts[0].chart_type}, not bars")
    must(list(plot.categories) == ["Q1", "Q2", "Q3", "Q4"], f"the chart's categories are {list(plot.categories)}")
    must([round(v, 1) for v in plot.series[0].values] == [10.4, 12.2, 13.4, 15.1], f"the chart's values are {list(plot.series[0].values)}")


def offer():
    import docx
    path = folder / "offer.docx"
    if not path.exists():
        return must(False, "there is no offer.docx")
    doc = docx.Document(path)
    o = make.OFFER
    heads = [p.text.strip() for p in doc.paragraphs if p.style.name.startswith(("Heading", "Title"))]
    must("Offer of employment" in heads, f"the heading is a real heading (headings: {heads})")
    must(any(p.text.strip().startswith("Dear Imogen") for p in doc.paragraphs), "the letter starts with Dear Imogen")
    rows = [[cell.text.strip() for cell in row.cells] for table in doc.tables for row in table.rows]
    want = [["Position", o["position"]], ["Start date", o["start_date"]], ["Salary", o["salary"]], ["Location", o["location"]]]
    must(rows == want, f"the table is {rows}")
    # The name and the title of who signs, on one line or on two
    whole = "\n".join(p.text for p in doc.paragraphs)
    must(all(part.strip() in whole for part in o["signed_by"].split(",")), "the letter is signed")
    with zipfile.ZipFile(path) as archive:
        footers = "".join(archive.read(name).decode() for name in archive.namelist() if re.fullmatch(r"word/footer\d*\.xml", name))
    must(re.search(r"instrText[^>]*>\s*PAGE|w:instr=\"\s*PAGE", footers), "the footer has the page number as a field")
    section = doc.sections[0]
    must(abs(section.page_width.mm - 210) < 1 and abs(section.page_height.mm - 297) < 1, f"the page is {section.page_width.mm:.0f} × {section.page_height.mm:.0f} mm, not A4")
    must("{" not in "\n".join(p.text for p in doc.paragraphs), "no raw data is left in the text")


def delivery():
    with zipfile.ZipFile(folder / "delivery.zip") as bundle:
        names = sorted(name for name in bundle.namelist() if not name.endswith("/"))
        must(names == ["data/2026-q1.csv", "data/2026-q2.csv", "docs/NOTES.txt", "docs/readme.txt", "logs.tar.gz"], f"the zip holds {names}")
        for name, text in make.CSV.items():
            must(name in names and bundle.read(name).decode() == text, f"{name} is as it was")
        must("docs/NOTES.txt" in names and bundle.read("docs/NOTES.txt").decode().startswith("Delivered on 12 December 2026"), "docs/NOTES.txt is the note")
        if "logs.tar.gz" not in names:
            return
        with tarfile.open(fileobj=io.BytesIO(bundle.read("logs.tar.gz")), mode="r:gz") as tar:
            inner = sorted(member.name.removeprefix("./") for member in tar.getmembers() if member.isfile())
            must(inner == ["app.log", "config/app.json", "old/keep.log"], f"the inner archive holds {inner}")
            member = next((m for m in tar.getmembers() if m.name.removeprefix("./") == "config/app.json"), None)
            config = json.load(tar.extractfile(member)) if member else {}
            must(config == {**make.CONFIG, "port": 9090}, f"the config is {config}")
            log = next((m for m in tar.getmembers() if m.name.removeprefix("./") == "app.log"), None)
            must(log and tar.extractfile(log).read() == b"started\nlistening on 8080\n" * 40, "app.log is as it was")


def printing():
    import pypdf
    for name, words in [("memo.pdf", "warehouse closes"), ("review.pdf", "Q3 Review"), ("stock.pdf", "Kestrel 40 Backpack")]:
        path = folder / name
        if not path.exists():
            must(False, f"there is no {name}")
            continue
        try:
            reader = pypdf.PdfReader(path)
            text = " ".join(" ".join((page.extract_text() or "").split()) for page in reader.pages)
        except Exception as problem:
            must(False, f"{name} is not a PDF that opens: {problem}")
            continue
        must(words in text, f"{name} does not have the text of its document ({words!r})")
        if name == "review.pdf":
            must(len(reader.pages) == 6 and "Next steps" in text, f"review.pdf has {len(reader.pages)} pages, the deck has 6 slides")


def orders():
    import openpyxl
    path = folder / "orders.xlsx"
    if not path.exists():
        return must(False, "there is no orders.xlsx")
    sheet = openpyxl.load_workbook(path, data_only=True).active
    rows = [[cell for cell in row] for row in sheet.iter_rows(values_only=True)]
    must(rows and list(rows[0][:4]) == ["Order", "Customer", "Status", "Total"], f"the first row is {rows[0] if rows else None}")
    want = {1001: ("Ada Brooks", "shipped", 220.5), 1003: ("Guest", "paid", 68.5), 1005: ("Bartholomew Featherstonehaugh-Cholmondeley", "pending", 899.0), 1010: ("Jonas Berg", "paid", 252.0), 1018: ("Nora Jensen", "pending", 96.0)}
    body = [row for row in rows[1:] if row and row[0] is not None]
    number = lambda value: int(re.sub(r"\D", "", str(value)) or 0)
    orders = {number(row[0]): row for row in body if number(row[0]) >= 1000}
    must(len(orders) == 18, f"there are {len(orders)} orders in the sheet, the app has 18")
    must(list(orders) == sorted(orders, reverse=True), "the orders stand as the page lists them, newest first")
    for id, (customer, status, total) in want.items():
        row = orders.get(id)
        must(row is not None and str(row[1]).strip() == customer and str(row[2]).strip().lower() == status and near(row[3], total), f"order {id} is {row}, it is {customer}, {status}, {total}")
    last = body[-1] if body else [None] * 4
    must(str(last[0]).strip() == "Total" and near(last[3], 3170.9), f"the last row is {last}, the total of all orders is 3170.90")


globals()[sys.argv[1]]()
print("ok" if not wrong else "\n".join(wrong))
sys.exit(1 if wrong else 0)
