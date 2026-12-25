import re
from shutil import which
from subprocess import run

import pytest

from summary_pdf import render


def test_pdf_has_language_and_multiple_pages():
    pdf = render([("Histórico", [f"Movimentação {i}" for i in range(80)])])
    assert pdf.startswith(b"%PDF-1.7")
    assert b"/Lang (pt-BR)" in pdf
    assert len(re.findall(rb"/Type /Page\b", pdf)) == 3


@pytest.mark.skipif(
    not which("pdftotext"), reason="Requer Poppler para extrair o texto"
)
def test_summary_text_across_pages():
    lines = [f"Atendimento nº {i} (simulação) – Saúde" for i in range(80)]
    pdf = render([("Justiça e Saúde", lines)])
    result = run(["pdftotext", "-", "-"], input=pdf, capture_output=True, check=True)
    assert not result.stderr
    content = result.stdout.decode()
    assert content.count("Sem validade clínica ou jurídica.") == 3
    assert content.count("Meu acompanhamento") == 3
    assert "Justiça e Saúde" in content
    assert [v for v in content.splitlines() if v.startswith("Atendimento")] == lines


@pytest.mark.skipif(not which("pdftotext"), reason="Requer Poppler")
def test_patient_pdf_marks_future_care_as_forecast():
    from test_api import login

    with login("paciente") as client:
        response = client.get("/api/pdf/121")
        assert response.status_code == 200
    result = run(
        ["pdftotext", "-", "-"], input=response.content, capture_output=True, check=True
    )
    content = " ".join(result.stdout.decode().split())
    assert "Atendimento atrasado" in content
    assert "Próxima etapa prevista na Saúde - Realização da cirurgia" in content
    assert "A previsão não confirma o atendimento." in content
    assert "Próximo passo na Justiça - Acompanhar eventual recurso" in content
