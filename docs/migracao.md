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

## Repetição do comparativo

Prepare uma pasta externa contendo apenas os módulos Python de petsus/data e petsus/config.py da revisão 5b371a7 e respectivos arquivos de pacote. Revise a origem antes de executar. Não inclua Excel, banco, mídias, configurações privadas ou código não revisado. Com a amostra padrão de ./dev, execute na raiz, ajustando o caminho da pasta externa.

```bash
.venv/bin/pip install pandas
DJ_MODE=demo DJ_PASSWORD=$(cat .env.demo) PYTHONPATH=/tmp/djoriginal .venv/bin/python backend/compare_reference.py
```

A comparação usa a data civil 31/12/2025. Valida os dois municípios, cada um com base completa e recortes de exame, medicamento e cirurgia. As duas camadas comparam o mesmo conjunto de identificadores fictícios. Não se valida competência normativa ou protocolo clínico com este teste.

## Perfil e território na revisão 011

Em PETSUS 5b371a7, dashboard/views/patients.py elimina repetições por paciente antes do perfil e soma custos por pessoa. dashboard/views/geography.py usa os processos do recorte e divide o custo total pelo número de pessoas distintas para o indicador por paciente. O custo médio da tabela usa processos como denominador. A API v2 mantém um único município por gestor, inclusive nos cálculos regionais. As associações fictícias de Vila Aurora a PE e Vale Azul ao PR servem para testar esse limite.

Os campos de person e city são opcionais. Os cenários são atribuídos pela carga sintética, sem inferência clínica. Um indicador binário fica indisponível quando faltam respostas ou há menos de cinco pessoas de qualquer lado. Isso inclui zero, mais restritivo que _publishable_subset em dashboard/views/shared.py. As categorias do gráfico de sexo seguem a supressão complementar das demais distribuições. A proteção por recorte não elimina o risco de comparação entre consultas.

O comparativo usa as funções originais de enriquecimento e cálculo de indicadores. Para os novos campos verifica expectativas independentes em pandas com a mesma amostra. Não executa os renderizadores Streamlit dessas duas páginas. Ainda faltam mapa sem chamadas externas, condições clínicas e comparação visual lado a lado.

## Geografia e exportação na revisão 012

O mapa utiliza a [malha simplificada do IBGE](https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?formato=application/vnd.geo%2Bjson&qualidade=minima&intrarregiao=UF). A aplicação desenha os 27 caminhos locais de web/src/ufs.json em projeção equiretangular. Não envia consultas a geocodificadores. A UF destacada situa o município autorizado. Não representa um total estadual. Como os municípios são fictícios, o mapa não atribui coordenadas municipais nem exibe pontos de atendimento.

Para reproduzir a conversão, salve a resposta GeoJSON do link e execute `python scripts/uf_map.py malha.json > /tmp/ufs.json`. Compare com o arquivo versionado antes de atualizar. SHA-256 da entrada utilizada nesta revisão é `07c671aa87aa1ab296c446de6294df9827112782537b996c0a160284907e7c0f`. A fonte remota pode mudar.

Em dashboard/views/base_data.py do PETSUS, a exportação agrupa por município, UF, natureza e demanda. Aqui a UF depende do município autenticado e, no conjunto sintético fechado, a natureza depende do tipo. Medicamento corresponde a Medicamentos, Exame a Exames e Cirurgia a Cirurgia, como em compare_reference.py. As duas colunas foram acrescentadas ao final para preservar os índices anteriores. Caso surja uma relação de vários para vários, persistir a natureza por processo e rever agrupamento e supressão antes de aceitar novos dados.

## Governança da base — revisões 014 e 015

O PETSUS associa a última conferência à impressão digital da planilha em petsus/governance.py. Sua tela petsus/dashboard/support.py calcula a data planejada a partir da modificação do arquivo. Como a v2 importa lotes por transação e descarta o arquivo, cada conferência identifica uma tentativa aceita no município. O instante de inclusão desse lote substitui a alteração do arquivo local. O sistema não atribui datas de atualização às cargas históricas sem essa evidência.

A nota livre da referência foi preservada com confirmação, limite de 10 a 2.000 caracteres e acesso restrito à administração municipal. A equipe responsável é uma opção institucional fictícia, sem campo de nome pessoal. O teto de 365 dias e as três equipes são escolhas para a demonstração protegida. O controle de versão impede sobrescrita silenciosa por outro navegador. A definição de papéis, prazos reais e retenção de histórico e notas continua sujeita à validação institucional.

## Processos na revisão 016

Execute a migração seguida da carga de demonstração pelo ./dev. A carga recompõe a projeção de busca para os registros existentes e a importação a calcula para os novos. A coluna search_terms guarda item, fase, etapas e desfecho normalizados. A consulta usa parâmetros literais, com município e UF da sessão. O suporte recebe somente números. Por privacidade, a pesquisa por nome do requerente e a alternância entre municípios ficam fora desta versão. A ordem padrão de Processos é numérica e a de Andamento prioriza a última movimentação.

Os indicadores, cartões e termos de pesquisa consideram em andamento o processo cuja decisão simulada ainda não ocorreu na data de referência. O desfecho informado permanece na tabela de origem.

Para comparar também a busca, acrescente apenas o arquivo revisado dashboard/views/processes.py da mesma revisão à pasta externa, preservando o caminho. O comparador substitui Streamlit durante a importação e chama process_list com dados fictícios.

```bash
DJ_MODE=demo DJ_PASSWORD=$(cat .env.demo) PYTHONPATH=/tmp/djoriginal:/tmp/djoriginal/dashboard/views .venv/bin/python backend/compare_reference.py --processes
```

## Acompanhamento do paciente

A comparação com petsus/data/demo.py em 5b371a7 cobre 13 campos por processo. Os campos judicial_next, health_next e next_stage correspondem a proxima_acao_judicial, proxima_acao_saude e proxima_etapa. Até o início do fluxo de Saúde, a próxima etapa geral segue a Justiça. Após a intimação, acompanha o fluxo de Saúde, inclusive a manutenção do acompanhamento quando concluído.

A API mantém os nomes originais das etapas para a comparação. O campo health_forecast usa as expressões de backend/stages.py para descrever um evento futuro na interface e no PDF. Por exemplo, a previsão de realização da cirurgia não confirma que ela aconteceu. O histórico e o estado atual continuam usando a descrição do marco atingido. A orientação pessoal em next permanece separada desses eventos. Todas as regras são simulações e dependem de revisão institucional antes de qualquer uso real.

## Indicadores entre cargas na revisão 017

Antes de atualizar, faça uma cópia da base sintética. Execute ./dev no modo desejado para aplicar Alembic e recompor as projeções. O campo claim.analytics_ready mantém os registros anteriores visíveis. O índice parcial claim_pending limita o conjunto examinado pela rotina de atualização. A recomposição das projeções não altera esse campo.

Importações protegidas gravam os processos com analytics_ready falso. O PostgreSQL agrupa os registros ainda pendentes do município por mês de ajuizamento e demanda. Grupos com cinco ou mais pessoas distintas são liberados integralmente na transação da carga. O município é bloqueado com FOR NO KEY UPDATE pelo importador e FOR SHARE pelo cálculo de indicadores. A consulta operacional não depende da atualização estatística. A permissão de consultar casos individuais segue os vínculos da sessão.

Para repetir a validação, execute ./dev test e depois ./verify-access. O teste de integração em test_batches.py verifica separação entre municípios, meses, demandas e pessoas repetidas, o custo agregado, a nova contagem após a liberação e o acesso individual. A jornada protegida verifica o total anterior à atualização. A restauração verifica também o estado pendente de uma linha. Use a versão do código correspondente ao esquema ao validar cópias antigas.
