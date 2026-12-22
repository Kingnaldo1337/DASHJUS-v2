"""Resumo textual em A4, com fontes padrão do PDF e sem decodificação de imagens."""

from io import BytesIO
from textwrap import wrap

import pydyf

NAVY = (16 / 255, 47 / 255, 86 / 255)


def write_line(stream, x, y, text, size=12, bold=False):
    stream.begin_text()
    stream.set_font_size("Bold" if bold else "Regular", size)
    stream.move_text_to(x, y)
    # Somente dígitos hexadecimais entram no operador de texto do PDF.
    stream.show_text("<" + text.encode("cp1252").hex() + ">")
    stream.end_text()


def new_page(doc, fonts):
    stream = pydyf.Stream(compress=True)
    doc.add_object(stream)
    doc.add_page(
        pydyf.Dictionary(
            {
                "Type": "/Page",
                "Parent": doc.pages.reference,
                "MediaBox": pydyf.Array([0, 0, 595, 842]),
                "Resources": pydyf.Dictionary({"Font": fonts}),
                "Contents": stream.reference,
            }
        )
    )
    stream.set_color_rgb(*NAVY)
    stream.rectangle(0, 748, 595, 94)
    stream.fill()
    stream.set_color_rgb(1, 1, 1)
    write_line(stream, 40, 793, "DASHJUS   |   Meu acompanhamento", 21, True)
    write_line(
        stream,
        40,
        770,
        "Simulação com dados sintéticos   /   Referência 31/12/2025",
        11,
    )
    stream.set_color_rgb(*NAVY)
    write_line(stream, 40, 30, "Sem validade clínica ou jurídica.", 11)
    write_line(stream, 540, 30, str(doc.pages["Count"]), 11)
    return stream


def render(sections):
    doc = pydyf.PDF()
    doc.info["Title"] = pydyf.String("DASHJUS - Resumo sintético")
    doc.catalog["Lang"] = pydyf.String("pt-BR")
    fonts = pydyf.Dictionary({})
    for name, face in (("Regular", "Helvetica"), ("Bold", "Helvetica-Bold")):
        font = pydyf.Dictionary(
            {
                "Type": "/Font",
                "Subtype": "/Type1",
                "BaseFont": "/" + face,
                "Encoding": "/WinAnsiEncoding",
            }
        )
        doc.add_object(font)
        fonts[name] = font.reference
    page = new_page(doc, fonts)
    y = 712
    for title, lines in sections:
        if y < 110:
            page = new_page(doc, fonts)
            y = 712
        write_line(page, 40, y, title, 15, True)
        y -= 25
        for line in lines:
            for part in wrap(line, 70, break_on_hyphens=False):
                if y < 65:
                    page = new_page(doc, fonts)
                    y = 712
                write_line(page, 40, y, part)
                y -= 20
        y -= 16
    buf = BytesIO()
    doc.write(buf, version=b"1.7")
    return buf.getvalue()
