from sqlalchemy import text

from database import engine
from jurisdiction import jurisdiction
from tracking import project


def seed():
    with engine.begin() as c:
        c.execute(
            text("""
 INSERT INTO city VALUES(1,'Vila Aurora'),(2,'Vale Azul') ON CONFLICT DO NOTHING;
 INSERT INTO person SELECT i,1+(i-1)/30,18+i FROM generate_series(1,60) i ON CONFLICT DO NOTHING;
 INSERT INTO account(handle,city,patient,role) VALUES ('gestor',1,null,'gestor'),('paciente',1,1,'paciente'),('gestor2',2,null,'gestor'),('paciente2',1,2,'paciente') ON CONFLICT DO NOTHING;
 INSERT INTO claim
 SELECT i,1+(i-1)%60,date '2025-01-01'+((i*23+i/7)%300),
 (array['Procedente','Parcialmente procedente','Improcedente','Em andamento','Acordo'])[1+i%5],
 120+i*37.50, 10+i%50,
 (array['Medicamento','Cirurgia','Exame'])[1+i%3],
 (array['Medicamento A','Cirurgia B','Exame C'])[1+i%3],
 i%4=0,i%3=0,case when i%5=3 then 'Aguardando decisão' when i%5=2 then 'Sem ordem de cumprimento' else 'Em acompanhamento' end
 FROM generate_series(1,180) i ON CONFLICT DO NOTHING;
 """)
        )

        c.execute(
            text("""
        INSERT INTO movement(claim_id,at,track,description)
        SELECT id,filed,'Justiça','Ajuizamento' FROM claim
        UNION ALL SELECT id,filed+days,'Justiça',outcome FROM claim
        UNION ALL SELECT id,filed+days,'Saúde',health FROM claim
        ON CONFLICT DO NOTHING""")
        )
        project(c, c.execute(text("select * from claim")).mappings())
        for row in c.execute(
            text("select id,cost,filed from claim where demand='Medicamento'")
        ):
            component, group = [("CEAF", "1A"), ("Não incorporado", "-")][row.id % 2]
            c.execute(
                text(
                    "insert into treatment values(:id,:component,:group,:annual,:court) on conflict do nothing"
                ),
                {
                    "id": row.id,
                    "component": component,
                    "group": group,
                    "annual": row.cost,
                    "court": jurisdiction(component, group, row.cost, row.filed.year),
                },
            )


if __name__ == "__main__":
    seed()
