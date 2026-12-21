# Contrato de migração

Referência estática no [inventário](inventario.md). Streamlit 1.62, pandas, Plotly, openpyxl e ReportLab. SQLite para contas e governança, Excel para processos. Não abrir a base de origem. Comparar funções puras com entradas artificiais.

| Navegação (petsus/dashboard/navigation.py) | Comportamento a preservar |
|---|---|
| Visão Geral | Processos, pacientes únicos, custo, média de dias e mérito. Séries por mês, natureza, desfecho e itens |
| Processos | Lista da base autorizada, busca, assunto e fase |
| Andamento | Consulta individual, decisão, comunicação, prazo, próxima ação. Separar Justiça e Saúde |
| Demandas | Tipo, fase, liminar, urgência, causas e prevenção |
| Medicamentos | Protocolos, incorporação, preço por administração e dispensação |
| Competência | Custo anual, RENAME, esfera e responsabilidade. Limiar de 210 salários do ano, sem extrapolar tabela |
| Custos | Soma, ticket, dispersão, série temporal e especialidade |
| Geografia | Região, UF e município com supressão |
| Pacientes | Pessoas distintas, idade em décadas, perfil social e custo acumulado |
| Gestão interna | Cadastro, edição, exclusão, revisão de acesso e auditoria |
| Ajuda e feedback | Orientações, avaliação, erros e metadados |
| Meu acompanhamento | Situação, prazos, linha do tempo e orientação |
| Meus processos | Registros vinculados e PDF individual |
| Ajuda e contato | Suporte do paciente |

Prevenção e Base de Dados têm renderizadores fora do menu primário. Preservar triagem administrativa e exportação agregada. Transversais incluem login, cadastro vinculado, recuperação, alteração obrigatória, tours, calendário, assistente, VLibras, contraste e texto ampliado.

## Invariantes e riscos

- Aplicar vínculo antes de pesquisa, filtros, downloads e cálculos. O gestor original vê a base inteira em petsus/access.py. Restringir também por município. Evitar reidentificação por diferenças entre recortes.
- Datas de ajuizamento inclusivas, texto literal, união dentro de um campo e interseção entre campos. Proteger coortes abaixo de cinco pessoas distintas nas análises. Processos e Andamento são operacionais.
- Mérito inclui procedente, parcial e improcedente. Taxas integral e parcial separadas. Sem mérito, não se aplica. Liminares sobre total. Tempo até desfecho ou referência, não arquivamento. Decisão favorável não confirma entrega.
- Validar institucionalmente base legal, controlador, retenção, descarte, direitos dos titulares, resposta a incidentes e operadores externos antes de homologar. Não carregar scripts externos em telas clínicas sem revisão. Não transmitir conteúdo a IA.
- Comparação visual de referência por código de patient_ui.py e config.toml. Não executar o app legado com a planilha original. Validar fluxos e equivalência visual com substituição sintética em ambiente isolado.
