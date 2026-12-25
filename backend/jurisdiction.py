"""Simulação didática do PETSUS. Não determina competência jurídica."""

SALARY = {2024: 1412, 2025: 1518, 2026: 1621}


def jurisdiction(component, group, annual, year):
    federal = component in ("AF Onco", "CESAF") or (
        component == "CEAF" and group == "1A"
    )
    if component == "Não incorporado":
        if year not in SALARY:
            return "Não classificada"
        federal = annual >= 210 * SALARY[year]
    return "Justiça Federal" if federal else "Justiça Estadual"
