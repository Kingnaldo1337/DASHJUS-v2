"""Simulação determinística compatível com petsus/data/demo.py em 5b371a7."""

from datetime import date, timedelta
from zlib import crc32

from prevention import triage
from stages import (
    GENERAL_HEALTH_STAGES,
    JUDICIAL_STAGES,
    MEDICINE_STAGES,
    SURGERY_STAGES,
)

REFERENCE = date(2025, 12, 31)


def guidance(row):
    def pick(label, n):
        return crc32(f"{row['id']}-{label}".encode()) % n

    start = row["filed"]
    elapsed = (REFERENCE - start).days
    if elapsed < 0:
        raise ValueError("Ajuizamento posterior à referência")
    duration = max(7, row["days"])
    court = row["outcome"] if duration <= elapsed else "Em andamento"
    ended = court != "Em andamento"
    denied = court in ("Improcedente", "Extinto sem julgamento")
    granted = (
        row["urgent"] and row["injunction"] and elapsed >= 2 and court != "Improcedente"
    )
    judgment = start + timedelta(days=duration) if ended else None
    decision = (
        start + timedelta(days=min(5, elapsed))
        if granted
        else judgment
        if not denied
        else None
    )
    notice = decision + timedelta(days=1) if decision and decision < REFERENCE else None
    deadline = (
        notice + timedelta(days=[5, 10, 15, 30][pick("prazo", 4)]) if notice else None
    )
    closed = ended and elapsed - duration > 90 and not pick("encerrado", 4)
    order = (
        (10 if closed else 9)
        if ended
        else (7 if notice else 6)
        if granted
        else 2 + pick("judicial", 4)
    )
    stages = {"Cirurgia": SURGERY_STAGES, "Medicamento": MEDICINE_STAGES}.get(
        row["demand"], GENERAL_HEALTH_STAGES
    )
    step = (
        min(1 + pick("saude", len(stages)), 1 + (REFERENCE - notice).days)
        if notice
        else 0
    )
    done = step == len(stages)
    late = bool(deadline and deadline < REFERENCE and not done)
    stage = (
        stages[step - 1]
        if step
        else "Sem ordem de cumprimento após julgamento"
        if denied
        else "Aguardando intimação"
        if decision
        else "Aguardando ordem favorável"
    )
    if denied:
        action = "Converse com seu advogado ou com a Defensoria."
    elif done and row["demand"] == "Medicamento":
        action = "Confirme com a farmácia a próxima retirada."
    elif done:
        action = "Guarde os comprovantes e siga as orientações da equipe de saúde."
    elif late:
        action = "Procure seu advogado ou a Defensoria sobre o atraso."
    elif not step:
        action = "Acompanhe a decisão da Justiça."
    else:
        action = "Acompanhe o contato da equipe de saúde."
    events = [(start, "Justiça", "Ajuizamento")]
    if granted:
        events.append((decision, "Justiça", "Liminar concedida"))
    if judgment:
        events.append((judgment, "Justiça", court))
    if notice:
        events.append((notice, "Justiça", "Órgão responsável intimado"))
    if step:
        events.append((notice + timedelta(days=step - 1), "Saúde", stage))
    if closed:
        events.append((judgment + timedelta(days=90), "Justiça", "Encerramento"))
    return {
        "court": court
        if ended
        else "Decisão provisória favorável"
        if granted
        else "Aguardando decisão",
        "health": "Atendimento atrasado" if late else stage,
        "next": action,
        "deadline": deadline,
        "late": late,
        "judicial_stage": JUDICIAL_STAGES[order - 1],
        "health_stage": stage,
        "started": bool(step),
        "continuous": done and row["demand"] == "Medicamento",
        "notice": notice,
        "decision": decision,
        "effective_days": duration if ended else elapsed,
        "granted": granted,
        "last": max(x[0] for x in events),
        "events": sorted(events),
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
            [f"{r['at']:%d/%m/%Y}   {r['track']}   {r['description']}" for r in events],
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


def project(c, rows):
    from sqlalchemy import text

    items = []
    for row in rows:
        info = guidance(row)
        items.append(
            {
                "id": row["id"],
                "days": info["effective_days"],
                "granted": info["granted"],
                "last": info["last"],
                "justice": info["judicial_stage"],
                "care": info["health_stage"],
                "started": info["started"],
                "late": info["late"],
                "continuous": info["continuous"],
                **triage(row),
            }
        )
    if items:
        c.execute(
            text("""insert into projection
  (claim_id,effective_days,granted,last_event,justice_stage,care_stage,started,late,continuous,cause,avoidable,available)
  values(:id,:days,:granted,:last,:justice,:care,:started,:late,:continuous,:cause,:avoidable,:available)
  on conflict(claim_id) do update set effective_days=excluded.effective_days,granted=excluded.granted,last_event=excluded.last_event,
  justice_stage=excluded.justice_stage,care_stage=excluded.care_stage,
  started=excluded.started,late=excluded.late,continuous=excluded.continuous,cause=excluded.cause,avoidable=excluded.avoidable,available=excluded.available"""),
            items,
        )
