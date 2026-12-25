"""Simulação determinística compatível com petsus/data/demo.py em 5b371a7."""

from datetime import date, timedelta
from unicodedata import normalize
from zlib import crc32

from prevention import triage
from stages import (
    FORECAST_LABELS,
    GENERAL_HEALTH_STAGES,
    JUDICIAL_STAGES,
    MEDICINE_STAGES,
    SURGERY_STAGES,
)

REFERENCE = date(2025, 12, 31)


def normalize_search(value):
    return (
        normalize("NFKD", value.strip().lower())
        .encode("ascii", "ignore")
        .decode("ascii")
    )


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
    phase = "Conhecimento"
    if ended:
        phase = {
            "Acordo": "Encerrado por acordo",
            "Extinto sem julgamento": "Extinto",
        }.get(court, "Sentença")
    elif granted and notice:
        phase = "Cumprimento de decisão"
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
    if ended:
        judicial_next = "Acompanhar eventual recurso e trânsito em julgado"
    elif row["urgent"] and not granted:
        judicial_next = "Aguardar análise do pedido urgente"
    else:
        judicial_next = "Acompanhar próxima decisão judicial"
    if done:
        health_next = "Manter acompanhamento assistencial"
    elif step:
        health_next = stages[step]
    elif denied:
        health_next = "Consultar representante jurídico sobre a decisão e as opções de atendimento"
    else:
        health_next = "Acompanhar decisão e eventual intimação do órgão de saúde"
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
        "outcome": court,
        "court": court
        if ended
        else "Decisão provisória favorável"
        if granted
        else "Aguardando decisão",
        "health": "Atendimento atrasado" if late else stage,
        "next": action,
        "judicial_next": judicial_next,
        "health_next": health_next,
        "health_forecast": FORECAST_LABELS.get(health_next, health_next),
        "next_stage": health_next if step else judicial_next,
        "deadline": deadline,
        "late": late,
        "phase": phase,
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
    from summary_pdf import render

    info = guidance(row)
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
                "Próximo passo na Justiça - " + info["judicial_next"],
                "Próxima etapa prevista na Saúde - " + info["health_forecast"],
                "A previsão não confirma o atendimento.",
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
    return render(sections)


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
                "terms": normalize_search(
                    " ".join(
                        (
                            row["item"],
                            info["phase"],
                            info["judicial_stage"],
                            info["health_stage"],
                            info["outcome"],
                        )
                    )
                ),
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
  (claim_id,effective_days,granted,last_event,justice_stage,care_stage,started,late,continuous,cause,avoidable,available,search_terms)
  values(:id,:days,:granted,:last,:justice,:care,:started,:late,:continuous,:cause,:avoidable,:available,:terms)
  on conflict(claim_id) do update set effective_days=excluded.effective_days,granted=excluded.granted,last_event=excluded.last_event,
  justice_stage=excluded.justice_stage,care_stage=excluded.care_stage,search_terms=excluded.search_terms,
  started=excluded.started,late=excluded.late,continuous=excluded.continuous,cause=excluded.cause,avoidable=excluded.avoidable,available=excluded.available"""),
            items,
        )
