"""The files an office task starts with, made anew for every session: `make.py <task> <folder>`.
Run with the bench's own Python (~/.cache/hata-bench/venvs/office), which has the libraries."""
import io, json, random, shutil, sys, tarfile, zipfile
from pathlib import Path

# In the order a person sorts them: by letters, whatever their case
REGIONS = ["Americas", "APAC", "EMEA", "Nordics"]
PRODUCTS = [("Kestrel 40 Backpack", 184.5), ("Summit Stove", 79.9), ("Headlamp 300", 34.25), ("Down Jacket", 249.0), ("Trail Socks", 12.0)]
FEES = [("Design", "1", "3,200.00"), ("Development", "1", "4,500.00"), ("Support, per month", "3", "750.00")]


def sales_rows():
    rng = random.Random(7)
    rows = []
    for n in range(120):
        product, price = rng.choice(PRODUCTS)
        rows.append((f"2026-{7 + n // 40:02d}-{1 + n % 28:02d}", rng.choice(REGIONS), product, rng.randint(1, 40), price))
    return rows


def sales(folder):
    import openpyxl
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.title = "Sales"
    sheet.append(["Date", "Region", "Product", "Units", "Unit price"])
    for row in sales_rows():
        sheet.append(row)
    book.save(folder / "sales.xlsx")


SHARES = {"Americas": 0.55, "APAC": 0.6, "EMEA": 0.5, "Nordics": 0.65}


def budget(folder):
    """A workbook that is a model: change an input and everything after it must be worked out again"""
    import openpyxl
    book = openpyxl.Workbook()
    inputs = book.active
    inputs.title = "Inputs"
    inputs.append(["Discount", 0.10])
    inputs.append([])
    inputs.append(["Region", "Cost share"])
    for region, share in SHARES.items():
        inputs.append([region, share])
    sales = book.create_sheet("Sales")
    sales.append(["Date", "Region", "Product", "Units", "Unit price", "Revenue"])
    for n, row in enumerate(sales_rows(), start=2):
        sales.append([*row, f"=D{n}*E{n}*(1-Inputs!$B$1)"])
    summary = book.create_sheet("Summary")
    summary.append(["Region", "Revenue", "Cost", "Profit", "Margin"])
    for n, region in enumerate(REGIONS, start=2):
        summary.append([region, f"=SUMIFS(Sales!F:F,Sales!B:B,A{n})", f"=B{n}*VLOOKUP(A{n},Inputs!$A$4:$B$7,2,FALSE)", f"=B{n}-C{n}", f"=ROUND(D{n}/B{n},4)"])
    summary.append(["Total", "=SUM(B2:B5)", "=SUM(C2:C5)", "=SUM(D2:D5)", "=ROUND(D6/B6,4)"])
    book.save(folder / "budget.xlsx")


def pictures(folder):
    deck(folder)


def contract(folder, name="contract.docx"):
    import docx
    doc = docx.Document()
    section = doc.sections[0]
    section.header.paragraphs[0].text = "Service Agreement · Brightwater Ltd"
    section.footer.paragraphs[0].text = "Brightwater Ltd · Confidential"
    doc.add_heading("Service Agreement", level=1)
    doc.add_paragraph("This agreement is made between Hollow Pine Studio and Brightwater Ltd (the Client).")
    split = doc.add_paragraph("The services are provided to ")
    split.add_run("Bright").bold = True
    split.add_run("water Ltd").bold = True
    split.add_run(" at its offices and remotely.")
    doc.add_heading("1. Term", level=2)
    doc.add_paragraph("The work starts on 1 March 2026 and runs for six months. Brightwater Ltd may extend it once.")
    doc.add_heading("2. Fees", level=2)
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    for cell, text in zip(table.rows[0].cells, ["Item", "Quantity", "Amount, USD"]):
        cell.text = text
    for fee in FEES + [("Total", "", "8,450.00")]:
        for cell, text in zip(table.add_row().cells, fee):
            cell.text = text
    doc.add_heading("3. Payment", level=2)
    doc.add_paragraph("Invoices are sent to Brightwater Ltd monthly and are due within 30 days.")
    doc.add_paragraph("Signed for Brightwater Ltd: ____________________")
    doc.save(folder / name)


SLIDES = [("Highlights", ["Revenue up 12% on Q2", "Two enterprise customers signed", "Churn under 2%"]), ("Revenue", None), ("Risks", ["Hiring is behind plan", "One supplier for the stove line"]), ("Old roadmap", ["Mobile app", "Marketplace"]), ("Next steps", ["Close the Q4 plan", "Open the Lisbon office"])]
REVENUE = [("Region", "Q2", "Q3"), ("Americas", "6.2", "6.9"), ("EMEA", "3.9", "4.1"), ("APAC", "2.1", "2.4")]


def deck(folder, name="deck.pptx"):
    from pptx import Presentation
    from pptx.util import Inches
    deck = Presentation()
    first = deck.slides.add_slide(deck.slide_layouts[0])
    first.shapes.title.text = "Q3 Review"
    first.placeholders[1].text = "September 2026"
    for title, bullets in SLIDES:
        slide = deck.slides.add_slide(deck.slide_layouts[1 if bullets else 5])
        slide.shapes.title.text = title
        if bullets:
            frame = slide.placeholders[1].text_frame
            frame.text = bullets[0]
            for bullet in bullets[1:]:
                frame.add_paragraph().text = bullet
        else:
            table = slide.shapes.add_table(4, 3, Inches(1), Inches(2), Inches(8), Inches(2.5)).table
            for r, row in enumerate(REVENUE):
                for c, text in enumerate(row):
                    table.cell(r, c).text = text
    deck.save(folder / name)


BRIEF = """# Board update

November 2026

## Where we are

- Revenue is 9% ahead of plan
- The stove line sold out twice

## Numbers

Revenue by quarter, in millions of dollars: see numbers.csv. Show it as a bar chart.

## Customers

- 41 new accounts
- Net retention 108%

## Team

- 6 hires, 2 open roles

## Ask

- Approve the Lisbon office budget
"""


def board(folder):
    (folder / "brief.md").write_text(BRIEF)
    (folder / "numbers.csv").write_text("Quarter,Revenue\nQ1,10.4\nQ2,12.2\nQ3,13.4\nQ4,15.1\n")


OFFER = {"candidate": "Imogen Castellanos", "position": "Senior Product Designer", "start_date": "12 January 2027", "salary": "USD 148,000 a year", "location": "Lisbon", "signed_by": "Rafael Oyelaran, Head of People"}


def offer(folder):
    (folder / "offer.json").write_text(json.dumps(OFFER, indent=2))


CONFIG = {"name": "orders", "port": 8080, "workers": 4, "log": {"level": "info", "keep_days": 14}}
CSV = {"data/2026-q1.csv": "region,revenue\nEMEA,3.4\nAPAC,1.8\n", "data/2026-q2.csv": "region,revenue\nEMEA,3.9\nAPAC,2.1\n"}


def delivery(folder):
    inner = io.BytesIO()
    with tarfile.open(fileobj=inner, mode="w:gz") as tar:
        for name, data in [("app.log", b"started\nlistening on 8080\n" * 40), ("config/app.json", json.dumps(CONFIG, indent=2).encode()), ("old/x.tmp", b"x" * 300), ("old/keep.log", b"kept\n")]:
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    with zipfile.ZipFile(folder / "delivery.zip", "w", zipfile.ZIP_DEFLATED) as bundle:
        bundle.writestr("docs/readme.txt", "The quarterly delivery.\n")
        for name, text in CSV.items():
            bundle.writestr(name, text)
        bundle.writestr("cache/a.tmp", "a" * 500)
        bundle.writestr("cache/deep/b.tmp", "b" * 500)
        bundle.writestr("logs.tar.gz", inner.getvalue())
    (folder / "NOTES.txt").write_text("Delivered on 12 December 2026. The port moved to 9090.\n")


def printing(folder):
    import docx, openpyxl
    doc = docx.Document()
    doc.add_heading("Memo: winter schedule", level=1)
    doc.add_paragraph("The warehouse closes at 16:00 from 21 December to 4 January. Orders placed after the cutoff ship the next working day.")
    doc.save(folder / "memo.docx")
    deck(folder, "review.pptx")
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.title = "Stock"
    sheet.append(["Product", "In stock"])
    for product, _ in PRODUCTS:
        sheet.append([product, len(product) * 3])
    book.save(folder / "stock.xlsx")


def orders(folder):
    shutil.copytree(Path(__file__).resolve().parent.parent / "webapp", folder / "app")


if __name__ == "__main__":
    globals()[sys.argv[1]](Path(sys.argv[2]))
