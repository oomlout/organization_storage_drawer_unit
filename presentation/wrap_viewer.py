"""Publish the complete workshop guide as one offline, printable HTML file."""
from base64 import b64encode
from html import escape
from pathlib import Path
from string import Template

import fitz
from lxml import html


TEMPLATE = Path(__file__).with_name("wrap_viewer.html")
ATTACHMENTS = {
    "assembly.pdf": ("application/pdf", "Full PDF"),
    "cut-list.pdf": ("application/pdf", "Cut list · PDF"),
    "cut-sheet.pdf": ("application/pdf", "Cut sheet · PDF"),
    "print-list.pdf": ("application/pdf", "Print list · PDF"),
    "cuts.csv": ("text/csv", "Cut list · CSV"),
    "drilling.csv": ("text/csv", "Drill positions · CSV"),
    "cuts.svg": ("image/svg+xml", "Cut drawing · SVG"),
    "cuts.dxf": ("application/dxf", "Full-size outlines · DXF"),
}


def data_uri(mime, content):
    return f"data:{mime};base64," + b64encode(content).decode("ascii")


def page_image(page):
    # Glyph paths keep the printed type and drawings sharp without installed fonts.
    svg = page.get_svg_image(text_as_path=True)
    return data_uri("image/svg+xml", svg.encode("utf8"))


def attachment(folder, name):
    mime, label = ATTACHMENTS[name]
    return f'<a download="{name}" href="{data_uri(mime,(folder/name).read_bytes())}">{label}</a>'


def publish_viewer(folder, plan, **kwargs):
    kwargs.setdefault("template", TEMPLATE)
    title = escape(plan["settings"]["name"])
    with fitz.open(folder/"assembly.pdf") as book:
        entries = book.get_toc()
        if [entry[2] for entry in entries] != list(range(1, len(book)+1)):
            raise ValueError("Each guide page needs one ordered bookmark")
        contents, pages = [], []
        for page, (_, heading, num) in zip(book, entries):
            label = escape(heading) if num > 1 else "Cover"
            key = f"page-{num:02d}"
            contents.append(f'<a href="#{key}"><b>{num:02d}</b> {label}</a>')
            pages.append(
                f'<section id="{key}" aria-label="{num}. {label}">'
                f'<img alt="{label}" src="{page_image(page)}" draggable="false">'
                f'<div class="transcript">{escape(page.get_text())}</div></section>'
            )
    output = Template(kwargs["template"].read_text(encoding="utf8")).substitute(
        title=title, sku=plan["settings"]["bin"], contents="\n".join(contents),
        pages="\n".join(pages), pdf=attachment(folder,"assembly.pdf"),
        files="\n".join(attachment(folder,name) for name in ATTACHMENTS if name!="assembly.pdf"),
    )
    (folder/"assembly.html").write_text(output, encoding="utf8", newline="\n")


def check_viewer(folder):
    """Compare every embedded page and download to this build's source files."""
    doc = html.parse(str(folder/"assembly.html"), parser=html.HTMLParser(encoding="utf-8"))
    for attr in doc.xpath("//@src | //@href"):
        if not attr.startswith(("data:", "#page-")):
            raise ValueError("Assembly HTML requires an external resource")
    with fitz.open(folder/"assembly.pdf") as pdf:
        links = doc.xpath("//nav/a/@href")
        pages = doc.xpath("//main/section")
        if len(pages)!=len(pdf) or len(links)!=len(pdf):
            raise ValueError("Assembly HTML page count differs from the PDF")
        for number,(page,section,link) in enumerate(zip(pdf,pages,links),1):
            if (section.get("id")!=f"page-{number:02d}" or link!="#"+section.get("id")
                    or section.xpath("img/@src")!=[page_image(page)]):
                raise ValueError(f"Assembly HTML differs from PDF page {number}")
    for name,(mime,_) in ATTACHMENTS.items():
        if doc.xpath("//a[@download=$name]/@href", name=name)!=[data_uri(mime,(folder/name).read_bytes())]:
            raise ValueError(f"Incorrect offline attachment {name}")
