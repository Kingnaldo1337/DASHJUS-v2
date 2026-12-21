from sqlalchemy import text

from database import engine
from pharmacy import project_medicines
from tracking import project


def seed():
    with engine.begin() as c:
        c.execute(
            text("""
 INSERT INTO city(id,name) VALUES(1,'Vila Aurora'),(2,'Vale Azul') ON CONFLICT DO NOTHING;
 INSERT INTO person(id,city,age) SELECT i,1+(i-1)/30,18+i FROM generate_series(1,60) i ON CONFLICT DO NOTHING;
 UPDATE city SET uf='PE',region='Nordeste' WHERE id=1 AND uf IS NULL;
 UPDATE city SET uf='PR',region='Sul' WHERE id=2 AND uf IS NULL;
 UPDATE person SET sex=case when id%2=0 then 'Feminino' else 'Masculino' end,
 sus_only=id%5<3, disability=id%5=1, rare=id%7=0, low_income=id%5<2
 WHERE id between 1 and 60 AND sex IS NULL;
 UPDATE person SET clinical_group=case
   when id%10<4 then 'Condição A'
   when id%10<7 then 'Condição B'
   when id%10<9 then 'Condição C'
   else 'Condição D' end
 WHERE id between 1 and 60 AND clinical_group IS NULL;
 INSERT INTO account(handle,city,patient,role,municipal_admin) VALUES
 ('gestor',1,null,'gestor',true),('paciente',1,1,'paciente',false),
 ('gestor2',2,null,'gestor',true),('paciente2',1,2,'paciente',false) ON CONFLICT DO NOTHING;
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
        project_medicines(
            c,
            c.execute(
                text("select * from claim where demand='Medicamento'")
            ).mappings(),
        )


if __name__ == "__main__":
    seed()
