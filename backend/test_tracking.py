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
