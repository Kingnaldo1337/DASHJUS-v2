"""Regras de simulação de petsus/data/demo.py e prevention.py em 5b371a7."""

from zlib import crc32

CAUSES = {
    "Medicamentos": [
        "Falta pontual de medicamento",
        "Negativa administrativa",
        "Falha de comunicação",
        "Demanda de competência de outro ente",
    ],
    "Cirurgia": [
        "Ausência de vaga",
        "Demora na regulação",
        "Falta de prestador",
        "Falta de encaminhamento adequado",
    ],
    "Exames": [
        "Demora na regulação",
        "Falta de oferta",
        "Serviço disponível, mas não acessado",
        "Negativa administrativa",
    ],
    "Internação": [
        "Ausência de vaga",
        "Demora na regulação",
        "Falta de prestador",
        "Demanda de competência de outro ente",
    ],
    "Outros": [
        "Serviço disponível, mas não acessado",
        "Falha de comunicação",
        "Aguardando fluxo regular",
        "Falta de oferta",
        "Demora administrativa",
        "Problema de regulação",
    ],
}
ACTIONS = {
    "Serviço disponível, mas não acessado": "Facilitar agendamento, transporte e orientação de acesso.",
    "Aguardando fluxo regular": "Informar o prazo e revisar a oportunidade do atendimento administrativo.",
    "Falha de comunicação": "Orientar o usuário e confirmar que recebeu a informação sobre acesso.",
    "Demora administrativa": "Identificar a etapa pendente, o responsável e o prazo de resposta administrativa.",
    "Falta pontual de medicamento": "Revisar estoque e reposição antes de interromper o tratamento.",
    "Demora na regulação": "Revisar fila, prioridade e prazo do fluxo administrativo.",
    "Problema de regulação": "Conferir a solicitação na regulação e corrigir pendências de acesso.",
    "Falta de encaminhamento adequado": "Corrigir o encaminhamento e acompanhar sua aceitação.",
}


def triage(row):
    nature = {"Medicamento": "Medicamentos", "Exame": "Exames"}.get(
        row["demand"], row["demand"]
    )
    choices = CAUSES.get(nature, CAUSES["Outros"])
    cause = choices[crc32(f"{row['id']}-causa".encode()) % len(choices)]
    return {
        "cause": cause,
        "avoidable": cause in ACTIONS,
        "available": cause
        in (
            "Serviço disponível, mas não acessado",
            "Falha de comunicação",
            "Aguardando fluxo regular",
        ),
    }
