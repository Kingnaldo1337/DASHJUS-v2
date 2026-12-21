"""Orientações de acompanhamento para os cenários didáticos."""

from datetime import date, timedelta

REFERENCE = date(2025, 12, 31)


def guidance(row):
    decision = row["filed"] + timedelta(days=row["days"])
    court = row["outcome"]
    if court == "Improcedente":
        return {
            "court": court,
            "health": "Sem ordem de cumprimento",
            "next": "Converse com seu advogado ou com a Defensoria.",
            "deadline": None,
            "late": False,
        }
    if court == "Em andamento" and not row["injunction"]:
        return {
            "court": "Aguardando decisão",
            "health": "Atendimento ainda não iniciado",
            "next": "Acompanhe a decisão da Justiça.",
            "deadline": None,
            "late": False,
        }
    if court == "Em andamento":
        court = "Decisão provisória favorável"
    deadline = decision + timedelta(days=15)
    scenario = (row["id"] + row["id"] // 60) % 4
    if scenario == 0 and row["demand"] == "Medicamento":
        health, action = (
            "Entrega registrada",
            "Confirme com a farmácia a próxima retirada.",
        )
    elif scenario == 1:
        health, action = (
            "Atendimento realizado",
            "Guarde os comprovantes e siga as orientações da equipe de saúde.",
        )
    elif deadline < REFERENCE:
        health, action = (
            "Atendimento atrasado",
            "Procure seu advogado ou a Defensoria sobre o atraso.",
        )
    else:
        health, action = (
            "Atendimento em preparação",
            "Acompanhe o contato da equipe de saúde.",
        )
    return {
        "court": court,
        "health": health,
        "next": action,
        "deadline": deadline,
        "late": health == "Atendimento atrasado",
    }


def render_summary(row, events):
    from io import BytesIO

    from reportlab.lib.utils import simpleSplit
    from reportlab.pdfgen.canvas import Canvas

    buf = BytesIO()
    doc = Canvas(buf, pagesize=(595, 842))
    doc.setTitle("DASHJUS - Resumo sintético")
    info = guidance(row)

    def header():
        doc.setFillColor("#102F56")
        doc.rect(0, 748, 595, 94, fill=1, stroke=0)
        doc.setFillColor("white")
        doc.setFont("Helvetica-Bold", 21)
        doc.drawString(40, 793, "DASHJUS   |   Meu acompanhamento")
        doc.setFont("Helvetica", 11)
        doc.drawString(
            40, 770, "Simulação com dados sintéticos   /   Referência 31/12/2025"
        )
        doc.setFillColor("#102F56")
        doc.drawString(40, 30, "Sem validade clínica ou jurídica.")
        doc.drawRightString(552, 30, str(doc.getPageNumber()))

    header()
    y = 712
    sections = [
        (
            f"Processo #{row['id']} - {row['item']}",
            [f"Ajuizamento em {row['filed']:%d/%m/%Y}"],
        ),
        (
            "Justiça e Saúde",
            [
                info["court"],
                info["health"],
                "Uma decisão favorável não confirma a entrega.",
            ],
        ),
        (
            "Próximo passo",
            [
                info["next"],
                "Prazo simulado: "
                + (
                    info["deadline"].strftime("%d/%m/%Y")
                    if info["deadline"]
                    else "não informado"
                ),
            ],
        ),
        (
            "Histórico",
            [f"{r.at:%d/%m/%Y}   {r.track}   {r.description}" for r in events],
        ),
    ]
    for title, lines in sections:
        if y < 110:
            doc.showPage()
            header()
            y = 712
        doc.setFont("Helvetica-Bold", 15)
        doc.drawString(40, y, title)
        y -= 25
        for line in lines:
            for part in simpleSplit(line, "Helvetica", 12, 510):
                if y < 65:
                    doc.showPage()
                    header()
                    y = 712
                doc.setFont("Helvetica", 12)
                doc.drawString(40, y, part)
                y -= 20
        y -= 16
    doc.save()
    return buf.getvalue()
