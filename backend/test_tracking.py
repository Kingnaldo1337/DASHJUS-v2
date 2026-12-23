from datetime import date

from tracking import guidance


def test_actions():
    row = {
        "id": 3,
        "urgent": True,
        "outcome": "Em andamento",
        "injunction": False,
        "demand": "Exame",
        "days": 10,
        "filed": date(2025, 1, 1),
    }
    assert guidance(row)["deadline"] is None
    assert guidance({**row, "injunction": True})["late"]
    assert not guidance({**row, "injunction": True, "filed": date(2025, 12, 24)})[
        "late"
    ]
    assert "Defensoria" in guidance({**row, "outcome": "Improcedente"})["next"]
    assert (
        "farmácia"
        in guidance(
            {**row, "id": 12, "outcome": "Procedente", "demand": "Medicamento"}
        )["next"]
    )


def test_next_steps_before_and_after_notice():
    row = {
        "id": 3,
        "urgent": True,
        "outcome": "Em andamento",
        "injunction": False,
        "demand": "Exame",
        "days": 10,
        "filed": date(2025, 12, 25),
    }
    pending = guidance(row)
    assert (
        pending["next_stage"]
        == pending["judicial_next"]
        == "Aguardar análise do pedido urgente"
    )
    assert (
        pending["health_next"]
        == "Acompanhar decisão e eventual intimação do órgão de saúde"
    )
    notified = guidance({**row, "injunction": True})
    assert notified["health_stage"] == "Ordem recebida"
    assert notified["next_stage"] == notified["health_next"] == "Análise do cumprimento"
    assert notified["judicial_next"] == "Acompanhar próxima decisão judicial"
    denied = guidance({**row, "filed": date(2025, 1, 1), "outcome": "Improcedente"})
    assert denied["health_next"].startswith("Consultar representante jurídico")
    assert denied["next_stage"] == "Acompanhar eventual recurso e trânsito em julgado"
