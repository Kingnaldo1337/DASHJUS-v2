"""Leitura local de lotes sintéticos. A planilha nunca é persistida."""

from datetime import date, datetime
from decimal import Decimal
from io import BytesIO
from zipfile import ZipFile

from openpyxl import load_workbook
from sqlalchemy import text

from access import locked
from pharmacy import project_medicines
from tracking import REFERENCE, project

FIELDS = """processo_id data_ajuizamento paciente_id paciente sexo idade faixa_etaria municipio uf regiao latitude longitude condicao_clinica sus_exclusivo renda_familiar pcd doenca_rara natureza tipo_demanda item_demandado especialidade esfera fase_processual desfecho liminar urgente tempo_tramitacao_dias tempo_liminar_dias custo_estimado""".split()


def parse(content):
    if len(content) > 4_000_000:
        raise ValueError("Arquivo grande")
    with ZipFile(BytesIO(content)) as z:
        if sum(x.file_size for x in z.infolist()) > 20_000_000:
            raise ValueError("Lote grande")
    wb = load_workbook(BytesIO(content), read_only=True, keep_links=False)
    try:
        if "base_processos" not in wb.sheetnames:
            raise ValueError("Aba ausente")
        sheet = wb["base_processos"]
        if not sheet.max_column or sheet.max_column > 60 or sheet.max_row > 10001:
            raise ValueError("Dimensões inválidas")
        rows = sheet.values
        header = next(rows)
        if len(set(header)) != len(header) or set(FIELDS) - set(header):
            raise ValueError("Colunas inválidas")
        result = []
        ids = set()
        for i, values in enumerate(rows, 2):
            r = dict(zip(header, values, strict=True))
            try:
                if any(str(v).startswith("=") for v in values):
                    raise ValueError
                for field in [
                    "liminar",
                    "urgente",
                    "sus_exclusivo",
                    "pcd",
                    "doenca_rara",
                ]:
                    if r[field] not in ("Sim", "Não"):
                        raise ValueError
                for field in [
                    "processo_id",
                    "paciente_id",
                    "idade",
                    "tempo_tramitacao_dias",
                ]:
                    if type(r[field]) is not int or r[field] < 0:
                        raise ValueError
                if not (
                    1 <= r["paciente_id"] <= 60
                    and r["idade"] <= 119
                    and 181 <= r["processo_id"] <= 999999
                ):
                    raise ValueError
                if r["processo_id"] in ids or r["paciente"] != "Sintético " + str(
                    r["paciente_id"]
                ):
                    raise ValueError
                ids.add(r["processo_id"])
                if r["tipo_demanda"] not in ["Medicamento", "Exame", "Cirurgia"] or r[
                    "desfecho"
                ] not in [
                    "Procedente",
                    "Parcialmente procedente",
                    "Improcedente",
                    "Acordo",
                    "Em andamento",
                ]:
                    raise ValueError
                if r["item_demandado"] not in (
                    "Exame C",
                    "Cirurgia B",
                    "Medicamento A",
                ):
                    raise ValueError
                filed = r["data_ajuizamento"]
                if isinstance(filed, datetime):
                    filed = filed.date()
                if not isinstance(filed, date):
                    raise ValueError
                cost = Decimal(str(r["custo_estimado"]))
                if (
                    not cost.is_finite()
                    or cost < 0
                    or cost >= 10**12
                    or cost != cost.quantize(Decimal(".01"))
                ):
                    raise ValueError
                result.append(
                    {
                        "id": r["processo_id"],
                        "patient": r["paciente_id"],
                        "filed": filed,
                        "cost": cost,
                        "outcome": r["desfecho"],
                        "days": r["tempo_tramitacao_dias"],
                        "item": r["item_demandado"],
                        "demand": r["tipo_demanda"],
                        "urgent": r["urgente"] == "Sim",
                        "injunction": r["liminar"] == "Sim",
                        "age": r["idade"],
                        "city": r["municipio"],
                    }
                )
            except (ArithmeticError, TypeError, ValueError) as e:
                raise ValueError(f"Linha inválida {i}") from e
        if not result:
            raise ValueError("Lote vazio")
        return result
    finally:
        wb.close()


def release_groups(c, city, actor):
    # Cada execução considera também os lotes pendentes de cargas anteriores.
    released = c.execute(
        text("""
        with pending as materialized (
            select k.id, k.patient, k.demand, date_trunc('month', k.filed::timestamp) as month
            from claim k join person p on p.id=k.patient
            where p.city=:city and not k.analytics_ready
        ), eligible as (
            select demand, month from pending group by demand, month
            having count(distinct patient)>=5
        )
        update claim k set analytics_ready=true
        from pending p join eligible e using (demand, month)
        where k.id=p.id
        """),
        {"city": city},
    ).rowcount
    if released:
        c.execute(
            text(
                "insert into audit(actor,event) values(:actor,'Atualização dos indicadores por lote')"
            ),
            {"actor": actor},
        )


def import_demo(c, content, actor):
    rows = parse(content)
    for r in rows:
        if (
            r["filed"] > REFERENCE
            or r["days"] > 100000
            or r["filed"].year < 1900
            or not r["item"].startswith(r["demand"] + " ")
        ):
            raise ValueError("Inconsistência no lote")
    city = c.execute(
        text(
            "select city from account where id=:id and role='gestor' and active and (municipal_admin or import_grant) for share"
        ),
        {"id": actor},
    ).scalar()
    if not city:
        raise PermissionError
    people = {
        row.id: (row.age, row.name)
        for row in c.execute(
            text(
                "select p.id,p.age,c.name from person p join city c on p.city=c.id where p.city=:city"
            ),
            {"city": city},
        )
    }
    if any(people.get(r["patient"]) != (r["age"], r["city"]) for r in rows):
        raise PermissionError
    protected = locked()
    with c.begin_nested():
        if protected:
            # Serializar cargas do mesmo município antes de avaliar o limiar.
            c.execute(
                text("select id from city where id=:city for no key update"),
                {"city": city},
            )
        c.execute(
            text("""insert into claim(id,patient,filed,outcome,cost,days,item,demand,urgent,injunction,health,analytics_ready)
  values(:id,:patient,:filed,:outcome,:cost,:days,:item,:demand,:urgent,:injunction,'A confirmar',:ready)"""),
            [{**r, "ready": not protected} for r in rows],
        )
        c.execute(
            text(
                "insert into movement(claim_id,at,track,description) values(:id,:filed,'Justiça','Ajuizamento')"
            ),
            rows,
        )
        c.execute(
            text(
                "insert into audit(actor,event) values(:actor,'Importação sintética')"
            ),
            {"actor": actor},
        )
        project(c, rows)
        project_medicines(c, rows)
        if protected:
            release_groups(c, city, actor)
    return len(rows)


def template(city, patient):
    from openpyxl import Workbook

    book = Workbook()
    sheet = book.active
    sheet.title = "base_processos"
    sheet.append(FIELDS)
    row = {
        "processo_id": 500 + patient,
        "paciente_id": patient,
        "paciente": f"Sintético {patient}",
        "municipio": city,
        "idade": 18 + patient,
        "tipo_demanda": "Exame",
        "item_demandado": "Exame C",
        "desfecho": "Em andamento",
        "data_ajuizamento": date(2025, 1, 1),
        "tempo_tramitacao_dias": 30,
        "custo_estimado": 10,
        "urgente": "Não",
        "liminar": "Não",
        "sus_exclusivo": "Sim",
        "pcd": "Não",
        "doenca_rara": "Não",
    }
    sheet.append([row.get(k) for k in FIELDS])
    data = BytesIO()
    book.save(data)
    return data.getvalue()
