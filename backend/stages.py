"""Etapas de PETSUS 5b371a7, petsus/data/demo.py."""

JUDICIAL_STAGES = (
    "Documentação preparada",
    "Processo protocolado",
    "Processo distribuído",
    "Análise técnica",
    "Aguardando decisão",
    "Decisão judicial",
    "Órgão responsável intimado",
    "Cumprimento em acompanhamento",
    "Sentença",
    "Recursos / trânsito em julgado / encerramento",
)
MEDICINE_STAGES = (
    "Ordem recebida",
    "Análise do cumprimento",
    "Estoque verificado",
    "Aquisição, se necessária",
    "Produto recebido",
    "Disponível para dispensação",
    "Paciente comunicado",
    "Medicamento entregue",
)
SURGERY_STAGES = (
    "Ordem recebida",
    "Regulação",
    "Hospital definido",
    "Pré-operatório",
    "Cirurgia autorizada",
    "Cirurgia agendada",
    "Paciente convocado",
    "Cirurgia realizada",
    "Acompanhamento pós-operatório",
)
GENERAL_HEALTH_STAGES = (
    "Ordem recebida",
    "Análise do cumprimento",
    "Regulação ou disponibilidade verificada",
    "Providência administrativa",
    "Serviço ou item disponibilizado",
    "Paciente comunicado",
    "Tratamento ou procedimento realizado",
)

# O legado nomeia marcos já atingidos. Para previsões, evitar sugerir conclusão.
FORECAST_LABELS = {
    "Estoque verificado": "Verificação do estoque",
    "Produto recebido": "Recebimento do produto",
    "Disponível para dispensação": "Disponibilização para retirada",
    "Paciente comunicado": "Comunicação ao paciente",
    "Medicamento entregue": "Entrega do medicamento",
    "Hospital definido": "Definição do hospital",
    "Cirurgia autorizada": "Autorização da cirurgia",
    "Cirurgia agendada": "Agendamento da cirurgia",
    "Paciente convocado": "Convocação do paciente",
    "Cirurgia realizada": "Realização da cirurgia",
    "Regulação ou disponibilidade verificada": "Verificação da regulação ou disponibilidade",
    "Serviço ou item disponibilizado": "Disponibilização do serviço ou item",
    "Tratamento ou procedimento realizado": "Realização do tratamento ou procedimento",
}
