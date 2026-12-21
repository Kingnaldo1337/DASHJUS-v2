from test_api import login


def test_no_subtraction_from_available_card():
    result = login("gestor").get("/api/metrics").json()
    assert result["avoidable"] == 44 and result["available"] == 13
    # Se os sete casos de comunicação fossem publicados, restariam seis
    # de acesso distribuídos entre apenas quatro pessoas.
    for key in ("actions", "causes"):
        assert "Serviço disponível, mas não acessado" not in result[key]
        assert "Falha de comunicação" not in result[key]
    assert result["causes"]["Demora na regulação"] == 16
