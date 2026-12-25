# DASHJUS 2.0 — Progresso do desenvolvimento

## Situação inicial

Status em desenvolvimento. Há uma aplicação local integrada com dados sintéticos. A marcação indica validação do item no escopo local descrito no registro. Itens em aberto incluem entregas parciais, sem equivalência integral demonstrada.

Projeto original:
https://github.com/Kingnaldo1337/PETSUS

Objetivo: migrar a aplicação Streamlit para React,
FastAPI e PostgreSQL, preservando as funcionalidades
existentes e melhorando segurança e escalabilidade.

## Etapa 1 — Análise do sistema original

- [x] Inventariar todas as telas.
- [ ] Inventariar todas as funcionalidades.
- [ ] Mapear regras de negócio.
- [x] Identificar dependências.
- [ ] Registrar comportamento dos indicadores.
- [x] Identificar riscos e limitações.

## Etapa 2 — Infraestrutura e arquitetura

- [x] Criar estrutura do frontend.
- [x] Criar estrutura do backend.
- [x] Configurar Docker.
- [ ] Configurar ambientes.
- [x] Configurar GitHub Actions.
- [x] Configurar testes automatizados.

## Etapa 3 — Banco de dados

- [x] Criar modelo relacional.
- [x] Configurar PostgreSQL.
- [x] Implementar migrações.
- [x] Criar dados sintéticos.
- [x] Implementar importação do Excel.
- [x] Testar persistência e consistência.

## Etapa 4 — Autenticação e permissões

- [x] Login.
- [x] Cadastro autorizado.
- [ ] Recuperação de senha.
- [x] Autenticação multifator.
- [ ] Controle de sessões.
- [x] Isolamento por paciente.
- [x] Controle de acesso por município.
- [ ] Auditoria de autenticação.
- [ ] Testes de segurança.

## Etapa 5 — Portal do gestor

- [ ] Visão geral.
- [ ] Processos.
- [ ] Andamento.
- [ ] Demandas.
- [ ] Medicamentos.
- [ ] Competência.
- [ ] Custos.
- [ ] Geografia.
- [ ] Pacientes.
- [ ] Feedback.
- [ ] Gráficos e filtros.
- [ ] Comparação com o sistema original.

## Etapa 6 — Portal do paciente

- [ ] Meu acompanhamento.
- [ ] Meus processos.
- [x] Histórico de movimentações.
- [ ] Relatórios PDF.
- [ ] Ajuda e contato.
- [ ] Acessibilidade.
- [x] Testes de isolamento.

## Etapa 7 — Administração

- [ ] Gestão de usuários.
- [ ] Gestão de municípios.
- [ ] Gestão de permissões.
- [ ] Gestão de importações.
- [ ] Feedback.
- [ ] Auditoria.
- [ ] Configurações administrativas.

## Etapa 8 — Segurança e privacidade

- [ ] Revisar autenticação.
- [ ] Revisar autorização.
- [ ] Revisar exposição de dados.
- [ ] Implementar rate limiting.
- [ ] Revisar logs.
- [x] Auditar dependências.
- [ ] Testar backups e restauração.
- [x] Documentar requisitos da LGPD.

## Etapa 9 — Validação

- [x] Testes unitários do backend.
- [x] Testes de integração.
- [x] Testes unitários do frontend.
- [x] Testes ponta a ponta.
- [ ] Testes de carga.
- [x] Testes responsivos.
- [ ] Testes de acessibilidade.
- [ ] Revisão de segurança.

## Etapa 10 — Implantação

- [ ] Documentação técnica.
- [x] Documentação de instalação.
- [ ] Ambiente de homologação.
- [ ] Configuração HTTPS.
- [ ] Configuração de domínio.
- [ ] Monitoramento.
- [ ] Validação humana final.

## Registro de execução

Etapa 1 — docs/inventario.md e docs/migracao.md registram a leitura AST dos módulos e testes Python, navegação, regras e riscos. Comparação dinâmica pendente.

## Testes

Infraestrutura — ./dev test aplicou Alembic 001 em PostgreSQL 16 e verificou a carga repetida de 180 processos sintéticos (1 teste aprovado).

## Decisões técnicas

- React e TypeScript no frontend.
- FastAPI e Python no backend.
- PostgreSQL como banco principal.
- Preservação do repositório original.
- Desenvolvimento exclusivamente com dados sintéticos.

## Próxima ação

Reexecutar as verificações do README, conferir o último registro e ampliar as comparações sintéticas por página. Não executar app.py com a planilha do repositório de referência.

## API de demonstração

backend/api.py e test_api.py implementam escopo por município e paciente, sessões de demonstração, métricas, PDF básico, avaliação e eventos. Quatro testes aprovados em PostgreSQL, incluindo negações. Aviso de depreciação httpx. Na base de Vila Aurora (90 processos), os 12 campos comuns da API e de petsus/data/metrics.py em 5b371a7 coincidiram com erro inferior a 0,000001. Não há autenticação institucional. O seletor de perfil é exclusivo do banco sintético.

## Interface integrada e CI

web/src conecta os portais, filtros, gráficos Plotly, busca e download. web/e2e testa os dois perfis em Chromium a 390 e 1440 px. Vitest/RTL 2 aprovados, Playwright 2 aprovados, axe sem violações na visão geral e npm audit sem vulnerabilidades reportadas. Inspeção visual detectou sobreposição no menu móvel e SVGs de gráficos recortados. Corrigidos o dimensionamento dos botões, o seletor SVG e a renderização com grupos suprimidos. Screenshots revisadas após correção. A execução remota de .github/workflows/test.yml continua pendente.

## Acesso e recuperação locais

Migração 002, backend/access.py, web/src/Login.tsx, dev e README.md. Modo protegido com convite administrativo local de uso único, Argon2id, TOTP cifrado, limite de tentativas e revogação. Testes de API verificaram rejeição de sessão demo, convite usado, repetição de código e bloqueio. Pytest 5 aprovados, build e E2E demo 2 aprovados. ./verify-restore restaurou o dump por fluxo em banco descartável e conferiu conteúdo de 180 processos. Ainda faltam ciclo institucional de identidade, TLS, avaliação de ameaças, backup externo e recuperação integral. Não usar em produção.

## Acompanhamento e competência

Migração 003, seed, API, jurisdiction.py e componentes React. Movimentações por processo e trilhas de saúde e justiça, grupos de medicamentos, competência simulada, custos mensais e município. Sete testes backend aprovados, incluindo fronteiras anuais e autorização do histórico. Build, dois testes Vitest e dois Playwright aprovados com histórico e competência. Todos os nomes do menu principal têm destino, ainda com cobertura parcial. Faltam detalhamento clínico, protocolos, prazos e revisão de todos os recortes contra o legado.

## Importação sintética e ensaio local

backend/imports.py valida a aba base_processos e as colunas obrigatórias, restringe a amostras fictícias conhecidas e usa transação por lote. backend/test_imports.py validou rejeições e rollback em PostgreSQL. 14 testes aprovados. A importação ainda não está exposta à interface. Não carregar dados reais. backend/load_check.py validou 80 consultas a oito clientes concorrentes, p95 local 294 ms. Isso não mede capacidade de produção. pip-audit apontou pip 25.0.1, atualizado localmente para 26.3.1, nova auditoria sem achados conhecidos.

## Comparação visual com PETSUS 5b371a7

Executado o renderizador Streamlit original de Visão Geral isolado, com dados sintéticos, em Chromium. Os cartões mostram 90 processos, 30 pessoas, R$ 265,6 mil, 35 dias e 33,3% de procedência. Reproduzidos os três indicadores explicativos (33,3% parciais, 18 pendentes e 18 acordos), cores, ordem e orientação de barras em web/src. Corrigida a supressão complementar de grupo único em backend/api.py com regressão. 15 testes Python, 2 Vitest e 2 Playwright aprovados. O teste de referência abrange o renderizador da visão geral e não toda a navegação do legado.

## Administração local

Migração 004 vincula paciente e município no banco e impede contas duplicadas para o mesmo paciente. backend/api.py e web/src/Accounts.tsx permitem criação, suspensão e reativação no modo protegido, com auditoria e revogação. A exclusão física fica pendente de política de retenção. dev e verify-access criam banco temporário de teste. Pytest 16 aprovados. O primeiro teste protegido de navegador falhou por concorrência com Vite. Substituído por build estático em FastAPI local no banco temporário, com ativação TOTP, cadastro, suspensão e saída aprovados (1 Playwright). CI configurado, sem execução remota confirmada.

## Contêiner e privacidade

Dockerfile, compose.yaml, compose.ca.yaml, stack e backend/container_app.py servem o build estático e a API em 8080 com usuário sem privilégios. A instalação inicialmente rejeitou o certificado do proxy. O build passou usando o conjunto de CAs do sistema apenas na instalação. A primeira execução não conseguiu ler alembic.ini com permissões privadas. COPY com proprietário 10001 corrigiu o acesso. Banco e aplicação passaram nos healthchecks. docs/privacidade.md registra riscos e decisões de LGPD pendentes.

## Portal do paciente

A versão 2605969 passou nos dois testes Playwright em Docker. Em seguida, backend/tracking.py e web/src passaram a separar a seleção, a Justiça, a Saúde e o próximo passo. O prazo de 15 dias é um cenário sintético simplificado e exige comparação adicional com o enriquecimento do original. O PDF inclui histórico e o aviso de simulação. pdftotext confirmou o processo fictício 121, a situação de atraso e o histórico. 17 testes backend aprovados, build e 2 testes Playwright locais aprovados, incluindo axe no acompanhamento e na visão geral. Revisada a imagem móvel. Falta comparar todas as variantes de tratamento e relatório com o PETSUS.

## Correção do tempo e da liminar

O primeiro comparativo aplicava calculate_kpis diretamente aos campos de entrada. O PETSUS também executa enrich_process_tracking. Esta etapa substitui o prazo fixo e a média de 35 dias anteriores. Migração 005 e backend/tracking.py aplicam duração até a referência para pendências, decisão urgente, intimação e prazos determinísticos de 5, 10, 15 ou 30 dias. Resultado atualizado de Vila Aurora com 90 processos, 30 pacientes, custo de R$ 265.612,50, média de 74,6 dias, 3,33% de liminares e 33,33% de procedência. backend/compare_reference.py confirmou nove campos por processo nos 180 casos e 12 indicadores em cada um de oito recortes na revisão 5b371a7. Ver docs/migracao.md para repetir. Pytest 17 aprovados e build TypeScript aprovado.

## Ajuda e feedback

Migração 006, backend/support.py, web/src/Support.tsx e content.ts. Relatos categorizados com verificação de vínculo, resposta municipal e escore opcional de usabilidade sem identificador na tabela de escores. Pytest 18 aprovados, incluindo isolamento de relatos e extremos do escore. As duas jornadas Playwright passaram. O teste de integração com o substituto local de VLibras falhou com srcDoc. Após mover o glossário para web/public/libras.html, o teste isolado de ajuda e envio passou. O iframe aceita apenas scripts, sem dados do usuário. Não foi validada a tradução externa real. Não há autorização para compartilhar registros com serviços externos.

## Separação dos modos e sessões

O modo protegido agora usa outro projeto Compose, volume PostgreSQL, porta 55434 e credencial local. Uma ativação de teste de gestor2 produziu uma conta com hash no protegido e nenhuma correspondente com hash no demonstrativo. Convite consumido e arquivo de teste removido. A API limita corpos e oculta parâmetros SQL de exceções. O cliente limpa a tela ao expirar a sessão. Pytest 19 aprovados, Playwright protegido 1 aprovado, relógio simulado 1 aprovado. A política CSP do build estático precisa ser avaliada na homologação.

## Filtros analíticos

backend/filters.py, API e Analytics.tsx aplicam intervalo inclusivo, desfechos múltiplos, liminar, urgência, idade, componente e competência. Gráficos de tipo, item e custo por demanda. Pytest 20 aprovados. Build aprovado. Quatro jornadas no navegador passaram, a quinta esgotou o tempo ao localizar Demanda pelo texto do rótulo. Após usar a função e nome acessíveis da caixa de seleção, a jornada de supressão e limpeza passou isoladamente.

## Excel no modo protegido

backend/batches.py, imports.py e web/src/Import.tsx permitem baixar um modelo por município, importar o lote em transação e detectar duplicidade. API bloqueada no seletor de demonstração. Pytest 21 aprovados. ./verify-access aprovou o download, a importação e a rejeição de nova tentativa no Chromium. Vitest 2 aprovados e npm audit sem achados. Limitações e colunas da amostra descritas no README. A integração com Excel institucional ainda depende de validação e autorização.

## Reprodutibilidade

backend/requirements.lock fixa as versões resolvidas para Python 3.12 em Linux. O npm recusou a combinação de typescript-eslint com TypeScript 7 por incompatibilidade de versões. Adotado Oxlint com React e acessibilidade, sem ignorar avisos. Corrigidas as saídas semânticas, a inicialização de estado e a consulta de filtros. Build TypeScript, lint frontend, pip check e dois testes Vitest aprovados. CI e Dockerfile atualizados.

## Navegação do gestor

web/e2e/navigation.spec.ts percorreu o menu de 11 destinos em Chromium, verificou os gráficos por área, buscou o processo sintético 121, conferiu a ausência de cadastro no seletor aberto e testou o questionário de usabilidade com resultado 50/100. Teste aprovado em Vite e no build estático do Compose. docs/validacao.md contém o roteiro de aceite manual e lacunas de cobertura.

## Tutorial, assistente e leitura

web/src/Guide.tsx, main.tsx e style.css integram tutorial por página, respostas locais e leitura somente com voz local em português. Vitest 4 aprovados, lint e build aprovados. Playwright 7 aprovados em Vite, incluindo a navegação guiada e ausência de requisições na pergunta. A reprodução de áudio depende de voz instalada e não teve validação auditiva humana.

## Custos e pacientes

backend/distributions.py aplica a supressão complementar aos quartis por demanda e ao custo acumulado por paciente. A idade média usa pessoas distintas. O comparativo de backend/compare_reference.py passou para 13 indicadores comuns, quartis e faixas em oito recortes. A amostra de Vila Aurora tem 30 pacientes, média de 33,5 anos, 25 na faixa acima de mil até dez mil reais e cinco na faixa seguinte. Analytics.tsx e style.css exibem as tabelas. Aprovados 22 testes Python, 4 Vitest, 8 Playwright, Ruff, Oxlint e build. Revisão visual a 390 px motivou manter a primeira coluna visível ao rolar.

## Supressão dos cartões

backend/distributions.py confere tanto os grupos quanto seus complementos com contagem distinta. O contrato da API omite contagens auxiliares e sinaliza quais campos ficam nulos por privacidade. O recorte completo de Vila Aurora mantém o cálculo bruto de 3,33% de liminares em teste interno, mas a API agora suprime a taxa por grupo pequeno. Os testes diferenciam supressão de ausência de julgamento. Aprovados 23 testes Python, comparativo em oito recortes, build, lint, quatro Vitest e oito Playwright.

## Andamento do gestor

Migração 007 e tracking.py persistem as etapas judiciais e de saúde no recálculo sintético. API e interface exibem gráficos e cartões protegidos. No recorte de Vila Aurora, 54 processos têm cumprimento iniciado e 47 têm prazo vencido. O uso contínuo está suprimido. A consulta individual pesquisa a base municipal autorizada, sem limitar aos filtros analíticos. A comparação dos três indicadores e das distribuições protegidas passou nos oito recortes. Ruff, Oxlint, build, 24 testes Python e oito jornadas Playwright aprovados.

## Transações HTTP

O teste móvel voltou à entrada após escolher o gestor. Uma reprodução com a implementação anterior confirmou que uma segunda conexão PostgreSQL não via a sessão no momento de http.response.start. Dependências de transação em api.py, batches.py e support.py agora encerram a transação no fim da função antes de responder. A regressão de test_api.py falhou na implementação anterior e passou na nova. Seis execuções móveis em três trabalhadores passaram.

## Assistência farmacêutica

Migração 008, pharmacy.py, carga, importador, API e Analytics.tsx separam projeção anual, estimativa da causa e preço por administração. Exibem incorporação à RENAME, protocolo e dispensação com supressão. A amostra local usa o item fictício A com dois cenários (CEAF 1A e não incorporado), 12 administrações anuais e 30 demandas por município. Não corresponde a catálogo, prescrição ou preços oficiais. O modo de importação sintética considera os novos itens não incorporados. Validação integrada de 26 testes Python, lint, build e 8 Playwright. A equivalência por DCB e apresentação depende de novos cenários sintéticos.

## Exportação protegida

backend/exports.py, api.py e Analytics.tsx permitem ao gestor baixar CSV e Excel com estatísticas municipais filtradas por tipo de demanda. Há supressão complementar, auditoria e tratamento de fórmulas. test_exports.py e navigation.spec.ts cobrem a entrega. Passaram 27 testes Python, Oxlint, build e 9 jornadas Chromium. Faltam dimensões de UF e natureza.

## Recuperação da demonstração

verify-restore e scripts/backup_demo.py geraram cópia cifrada e validaram duas restaurações descartáveis. Doze tabelas idênticas, 180 processos, três tabelas temporárias vazias. Chave e arquivo com modo 600. Uma cópia truncada foi rejeitada antes da criação do banco. Ruff passou. README documenta o ensaio e suas limitações. Pendente custódia externa.

## Triagem em Demandas

Migração 009, prevention.py e tracking.py reproduzem causas simuladas, disponibilidade e classificação para revisão humana. API, distributions.py e Analytics.tsx exibem estatísticas e orientações das causas publicáveis. Em Vila Aurora há 44 de 90 processos potencialmente evitáveis (48,9%). A revisão em Chromium mostrou que o total disponível permitia deduzir uma categoria pequena. A supressão complementar passou a operar dentro de cada combinação de disponibilidade e evitabilidade. test_prevention.py cobre a regressão. Não há garantia contra inferência entre consultas sucessivas.

compare_reference.py confirmou os indicadores e grupos nos oito recortes da amostra. Passaram 28 testes Python, 4 Vitest, Ruff, Oxlint, build e o fluxo protegido de verify-access. O ensaio local de 80 requisições teve p95 de 186 ms. npm audit e pip-audit sobre o lock não apontaram vulnerabilidades conhecidas. Há aviso de depreciação do cliente HTTP de testes.

## Expiração por inatividade

A revisão de triagem passou em nove jornadas no Docker Compose. Em seguida, a migração 010 e api.py passaram a limitar sessões a 15 minutos ociosos e 30 minutos absolutos. Renovação por consulta autenticada com granularidade de 15 segundos. São parâmetros de desenvolvimento sujeitos à validação institucional. O cliente remove dados ao atingir o prazo comunicado pelo servidor. Limitações entre abas e downloads em docs/privacidade.md.

Na revisão 010 passaram 29 testes Python, quatro Vitest, Ruff, Oxlint, build, dez jornadas em Chromium no Vite e uma no modo protegido. test_api.py verificou renovação, limite absoluto e rejeição após inatividade. portals.spec.ts verificou a tela antes e depois da expiração. verify-restore confirmou 12 tabelas idênticas após a migração. O workflow agora inclui o ensaio, ainda sem execução remota.

## Retomada

Iniciar com ./dev e repetir a sequência do README. Próximas tarefas de paridade incluem mapear dimensões socioeconômicas e geográficas da referência, criar cenários fictícios, validar os indicadores e a supressão entre filtros. A gestão de municípios, delegação de permissões e homologação institucional continuam pendentes. Manter a demonstração isolada.

## Perfil e território — API 011

Conferido HEAD 5b371a7 do PETSUS e realizada leitura estrutural por AST dos 79 arquivos Python extraídos de aplicação, módulos e testes, sem abrir a planilha. Revisão específica de dashboard/views/patients.py, geography.py e shared.py. O inventário anterior segue válido como referência estática, sem comprovação de paridade integral.

backend/migrations/versions/profile.py, seed.py, distributions.py e api.py adicionam atributos sintéticos, perfil distinto com proteção do complemento, sexo, UF e região do município autorizado. Decisões e divergências em docs/migracao.md. test_api.py verificou dois municípios e recortes de 30, nove e quatro pessoas. Aprovados 30 testes em PostgreSQL (29 antes da alteração), Ruff e compare_reference.py em oito recortes. Persiste aviso de depreciação de httpx. Ensaio de 80 consultas com p95 de 289 ms. verify-restore confirmou 12 tabelas idênticas e 180 processos com sessões, convites e limites vazios. verify-access passou com segundo fator. npm audit e pip-audit no lock sem vulnerabilidades conhecidas.

## Perfil e território — interface

web/src/Analytics.tsx e style.css exibem os indicadores, custos por processo e pessoa e gráficos regionais e por sexo. Em web/e2e/navigation.spec.ts, a contagem de faixas foi delimitada à tabela de custos após a inclusão de cinco linhas sociais. O axe detectou rolagem sem teclado. Agora o foco acompanha a necessidade de rolagem. A inspeção em Chromium a 390 px mostrou sobreposição do cabeçalho municipal, corrigida ao reservar a coluna fixa para tabelas com cabeçalhos de linha. A captura durante o deslocamento ficou vazia em uma execução. Antecipada a captura e aguardado scrollend para evitar corrida no retorno à esquerda. Revistas as imagens das duas áreas. Aprovados Oxlint, build TypeScript, quatro Vitest e 11 Playwright com axe nas novas áreas.

Retomar com ./dev test e ./dev conforme README, repetir o comparativo de docs/migracao.md e revisar condições clínicas, mapa local e risco de inferência entre filtros. Seguem pendentes administração municipal e delegação, validação visual completa, homologação e decisões institucionais. Não usar dados reais.

## Condições clínicas — revisão 012

backend/migrations/versions/clinical.py, seed.py e api.py implementam um grupo simulado por pessoa e ranking de até dez categorias, conforme patients.py e charts.top_group do PETSUS. Para limitar a dedução entre filtros, o ranking fica indisponível fora da visão municipal completa ou com informação faltante. É uma restrição adicional em relação ao legado. Não resolve inferências sobre outros indicadores. A API não inclui a categoria no cadastro individual.

test_api.py e compare_reference.py verificaram 12 e nove pessoas nas categorias visíveis. As categorias de três e seis pessoas ficaram ocultas por supressão primária e complementar. Ruff, 31 testes Python em PostgreSQL e comparativo dos oito recortes passaram. O cálculo clínico usa expectativas sintéticas, sem executar o renderizador original.

## Exportações por UF e natureza

backend/api.py reaproveita a UF e a região do município autenticado. backend/exports.py acrescenta UF e natureza à prévia e aos arquivos protegidos, mantendo os índices das colunas anteriores. A relação entre natureza e demanda só vale para as três opções sintéticas. Ver docs/migracao.md. backend/test_exports.py conferiu CSV de Vila Aurora, Excel filtrado de Vale Azul e rejeições de acesso. 31 testes PostgreSQL e Ruff aprovados.

## Mapa local, ranking e validação da revisão 012

web/src/Analytics.tsx, style.css, ufs.json e scripts/uf_map.py apresentam as 27 UFs com destaque para a UF autorizada, fonte IBGE e texto equivalente. A referência geográfica é estadual para não atribuir localização a municípios inventados. docs/migracao.md registra a origem, a conversão e os limites. O ranking de condições simuladas usa contagens distintas e desaparece ao filtrar. A prévia da exportação inclui UF e natureza.

web/e2e/navigation.spec.ts confirmou que a jornada de mapa e ranking não fez requisições HTTP externas. Uma captura desktop foi recortada antes da montagem dos gráficos. Aguardar Plotly e centralizar a figura corrigiu a captura. Revistas imagens de mapa em desktop e celular e ranking em desktop. O Vite registrou notificações pendentes de ResizeObserver. A alteração do foco das tabelas passou ao próximo quadro de renderização e o aviso não se repetiu na suíte completa.

Passaram Ruff, Oxlint, build TypeScript, quatro Vitest, 12 Playwright com axe em telas selecionadas, uma jornada MFA, 31 testes Python e comparação de oito recortes. Restauração com 12 tabelas idênticas e 180 processos. npm audit e pip-audit no lock sem achados conhecidos. Ensaio de 80 consultas com p95 de 369 ms. É uma medição local isolada, acima dos 289 ms da revisão anterior. Investigar custo das consultas com medições repetidas. Persiste aviso de depreciação do cliente de testes HTTP.

Retomada pela sequência do README. Priorizar revisão de desempenho, limites para operações autenticadas, administração municipal e delegação explícita de permissões. Faltam comparação visual integral com o legado, homologação e validações humanas. Não usar dados reais ou publicar em produção.

## Desempenho do painel

backend/distributions.py consolida as dimensões de gráficos em uma consulta PostgreSQL com LATERAL e reutiliza as contagens por grupo para custos e volumes. backend/api.py usa o município já autorizado e o total protegido. As respostas JSON ordenadas antes e depois coincidiram em 22 combinações locais de município e filtro. A consulta completa caiu de 25 para 13 comandos SQL medidos com before_cursor_execute. backend/test_api.py inclui regressão de número de consultas, totais e dimensões vazias. Passaram 32 testes em PostgreSQL e Ruff.

Três execuções consecutivas de backend/load_check.py com 80 leituras e oito trabalhadores por rodada registraram p95 de 342, 250 e 226 ms antes, 158, 249 e 224 ms após a alteração. A mediana dos p95 passou de 250 para 224 ms neste ambiente sintético. Há variação entre rodadas. Não extrapolar para produção ou grandes coortes.

## Limites de operações protegidas

backend/limits.py e api.py aplicam janelas de cinco minutos por conta e operação com atualização atômica no PostgreSQL e Retry-After. backend/test_limits.py confirmou oito tentativas concorrentes em duas sessões, cinco processadas e três bloqueadas, isolamento entre contas e operações, expiração e saída. A aplicação demonstrativa não consome estas cotas. Ver docs/privacidade.md.

web/src/client.ts, Accounts.tsx e Import.tsx informam o prazo em minutos. client.test.ts cobre arredondamento e valores inválidos. web/e2e/access.spec.ts confirmou duplicidade, limite no sexto envio e saída no build protegido. Aprovados 33 testes Python, oito Vitest, Ruff, Oxlint, build e verify-access.

## Administração municipal e delegação — revisão 013

backend/migrations/versions/permissions.py e seed.py reservam a administração às duas contas municipais sintéticas originais. Decisão local de menor privilégio para gestores adicionais, inclusive os já cadastrados. A administração institucional ainda não foi definida. backend/api.py restringe contas e eventos no protegido, audita a concessão e revogação de importação e retira a concessão ao suspender. backend/imports.py revalida a permissão antes da gravação. backend/limits.py inclui a delegação na mesma cota de alterações. backend/test_limits.py verifica acesso de terceiros, tentativa de elevar permissões pelo cadastro, desvinculação após suspensão, auditoria e revogação na mesma sessão.

web/src/main.tsx, Accounts.tsx e style.css exibem o território, permissões e ações. web/e2e/access.spec.ts cobre concessão, revogação e axe a 390 px. Revisada a captura da lista de contas. Oxlint recusou aria-description nos botões. Substituído por aria-describedby apontando para o identificador visível. README e docs/privacidade.md registram o impacto da migração e a matriz local.

Na revisão 013 passaram 34 testes Python em PostgreSQL, oito Vitest, 12 Playwright na demonstração e um no protegido, build, Ruff e Oxlint. O comparativo cobriu 180 processos e oito recortes. Última rodada de 80 leituras com p95 de 160 ms na demonstração. verify-restore confirmou 12 tabelas idênticas e 180 processos, com sessões, convites e contadores vazios. npm audit e pip-audit no lock sem achados conhecidos. Persiste o aviso de depreciação de httpx. Não houve implantação nem execução confirmada de CI remoto.

Retomar pela sequência do README. A gestão de municípios é parcial, com exibição e isolamento dos dois territórios e delegação apenas de importações. Prosseguir com histórico de lotes, revisão da necessidade de acesso operacional por gestor, configurações municipais e comparações visuais por tela. A definição de administradores institucionais, homologação e uso real permanecem pendentes.

## Histórico e conferência de lotes — API 014

Referências em petsus/governance.py e petsus/dashboard/support.py do PETSUS 5b371a7. backend/migrations/versions/batches.py e backend/batches.py registram resultado e quantidade por lote sintético. A impressão SHA-256 permanece interna e só existe para planilhas aceitas. A API identifica tentativas por UUID. Rejeições de formato, escopo ou duplicidade são registradas após desfazer eventuais inserções parciais. Falhas anteriores ao processamento (sessão, tamanho, cota) ficam fora do histórico. Não há reconstrução retroativa de lotes antigos.

Administradores consultam o município e registram conferências sucessivas com confirmação e nota. Importadores delegados consultam seus próprios envios e a data da última conferência, sem o texto. O histórico usa páginas de dez itens e cursor restrito ao mesmo escopo. backend/test_batches.py validou acesso negado, paginação, rollback, confirmação obrigatória, notas, eventos e revogação. Aprovados 35 testes em PostgreSQL e Ruff. Falta validar o fluxo em navegador.

## Histórico e conferência — interface

web/src/BatchHistory.tsx, Import.tsx, main.tsx e style.css exibem tentativas em horário de Fortaleza e a última conferência permitida. web/e2e/access.spec.ts verificou o formulário, salvamento, recarga após duplicidade e cinco tentativas registradas após seis envios (o último recebeu 429). Inspecionadas duas capturas de Chromium a 390 px. Axe sem violações detectadas na tela de conferência. Passaram Oxlint, oito Vitest, build e verify-access. README atualizado. Próxima tarefa municipal é configurar equipe e periodicidade da revisão.

## Equipe e planejamento municipal — revisão 015

backend/migrations/versions/review_plan.py, review_plan.py e api.py configuram equipe fictícia e intervalo de 0 a 365 dias com controle de versão, auditoria e restrição à administração municipal. O cálculo usa a última importação aceita em horário de Fortaleza. test_batches.py cobre isolamento, recusa para delegados, mudança de ano, janela desativada, lote inválido e edição concorrente. web/src/ReviewPlan.tsx, Import.tsx, client.ts, main.tsx e style.css mostram a programação e a referência de cálculo separadamente. Roteiro em web/e2e/access.spec.ts, README.md e docs/migracao.md. Revisada a captura móvel com intervalo semanal.

Aprovados 36 testes em PostgreSQL, oito Vitest, 12 Playwright na demonstração, um protegido, Ruff, Oxlint e build. Comparativo com 180 processos e oito recortes. 80 leituras com p95 de 344 ms. Restauração de 14 tabelas idênticas na demonstração (as duas tabelas de lote não têm dados no modo aberto). npm audit sem achados. pip-audit sinalizou CVE-2026-137940 no Pillow 13.0.0, dependência do ReportLab, sem versão corrigida publicada na consulta. O resumo usa texto e retângulos, sem operações ImageMath. Próximo passo é retirar essa dependência e conferir os PDFs.

## Regressão de relógio no MFA

Durante a validação da troca do gerador de relatórios, test_mfa falhou uma vez com 401 na ativação. O teste dependia do instante real entre a geração do código e a conferência e simulava um novo período diminuindo last_step no banco. A passagem de janela é uma causa possível, sem confirmação do instante da falha. backend/test_api.py agora fixa o relógio de validação apenas nos testes e avança um segundo de 23:59:59 para 00:00:00. Mantida a verificação de rejeição por repetição. O código da autenticação não mudou. A nova execução passou em 38 testes, incluindo os dois novos de PDF.

## PDF textual e auditoria de dependências

backend/summary_pdf.py e tracking.py usam pydyf 0.13.0. Removidos ReportLab e Pillow dos requisitos, do lock e do ambiente virtual local. A dependência de imagens trazia CVE-2026-137940 e o resumo só precisa de texto e formas. pip check, pip-audit no lock e npm audit voltaram a passar sem achados. README explica a instalação limpa e os limites de caracteres. O relatório ainda não tem marcação estrutural PDF/UA.

O texto extraído com pdftotext, normalizando espaços, coincidiu nos 180 resumos antes e depois. Revisada a imagem do processo sintético 121 e das três páginas de teste. Na primeira execução do novo teste, 65 linhas couberam em duas páginas e o formato compacto do PDF não tinha quebra de linha após /Page. backend/test_summary_pdf.py agora usa 80 linhas, verifica a fronteira da palavra e confirma todas as linhas extraídas na ordem. Poppler incluído em .github/workflows/test.yml, execução remota não confirmada. Aprovados 38 testes em PostgreSQL, 12 jornadas demo e uma protegida no Chromium, comparativo em oito recortes e Ruff.

Na revisão de minimização, identificado que /api/home envia ao gestor os processos do município mesmo ao abrir apenas indicadores. Próxima tarefa é separar busca operacional e paginar na API, mantendo o acesso dos pacientes restrito aos próprios processos.

## Minimização e busca municipal

backend/api.py, limits.py e test_api.py separam a consulta de processos da abertura do portal. A amostra de Vila Aurora passou de 45.799 bytes com 90 processos para 141 bytes com zero processos em /api/home do gestor. O paciente manteve os três registros próprios e 1.687 bytes. A busca literal paginada rejeita parâmetros de município, limita a dez itens e devolve apenas números para sugestões de vínculo. A cota do protegido é de 180 consultas por conta em cinco minutos. Ver docs/privacidade.md.

web/src/useCaseSearch.ts, main.tsx, Support.tsx e style.css aplicam atraso de 250 ms durante a digitação, descartam respostas obsoletas e mantêm a busca local de pacientes. Oxlint apontou opções sem rótulo. Incluído o número de processo na descrição da sugestão. web/e2e/navigation.spec.ts verificou entrada sem busca individual, página 2, filtro, ausência de resultado fora do município, sugestões e axe a 390 px. Inspecionada a captura no Chromium. A paginação por deslocamento pode variar durante uma importação concorrente e não impede que o gestor autorizado consulte a base página por página.

Passaram 39 testes Python, oito Vitest, 13 Playwright na demonstração, um Playwright protegido, build, Ruff e Oxlint. Comparativo de 180 processos e oito recortes aprovado. A restauração confirmou 14 tabelas idênticas, 180 processos e três tabelas transitórias vazias. npm audit e pip-audit no lock sem achados conhecidos. O ensaio local de indicadores teve p95 de 526 ms e as três repetições com 80 leituras cada tiveram 330, 298 e 331 ms. Há variação importante e não foi estabelecida meta institucional de desempenho. Persiste o aviso de depreciação do cliente HTTP de testes.

Retomar com o ambiente atualizado conforme README e repetir ./dev test e ./dev. Próximos trabalhos incluem restaurar um banco descartável com lotes e conferências sintéticos preenchidos, validar o desempenho com volumes maiores, comparar fluxos operacionais com o legado e revisar permissões de consulta individual. A matriz de acesso institucional, titularidade municipal, retenção, validação de acessibilidade humana e homologação continuam pendentes. Não publicar ou conectar dados reais.

## Recuperação com governança preenchida

verify-access e scripts/backup_demo.py reutilizam o banco temporário do fluxo protegido, param o servidor e restauram em outro banco descartável com chave e cópia Fernet em memória. O teste exige marcadores de sessão e convite vencidos e contadores na origem, rejeita cópia truncada e confere a relação entre lote, parecer, auditoria e plano semanal no destino. Não grava o arquivo do teste protegido. README atualizado.

Na retomada passaram os 39 testes Python. A jornada protegida passou no Chromium e a restauração confirmou 14 tabelas idênticas, 181 processos, um lote aceito, quatro duplicidades, uma revisão e estado transitório vazio. Conferida a remoção dos dois bancos de teste. O teste cobre dados e vínculos, sem recuperação de identidade em outro host.

## Ensaio de volume

dev, backend/volume_check.py e README implementam ./dev volume para leituras em PostgreSQL descartável com 18.000 processos sintéticos e 6.000 pessoas. Só a amostra de teste é expandida. Validam-se totais, custos e escopo antes de relatar tempos. O p95 local inicial em 20 consultas com quatro trabalhadores foi 1.287 ms para o painel e 491 ms para o filtro Exame. Na leitura individual instrumentada a consulta das séries levou 191,9 ms e foi a mais cara. Próximo passo é reduzir o volume intermediário das séries sem alterar as regras de supressão. Também passou a restauração da demonstração normal com 14 tabelas e 180 processos.

## Séries e privacidade em volume

backend/distributions.py materializa apenas o recorte autorizado, agrega por dimensão e une resultados reduzidos. Os indicadores sociais agora retornam totais do PostgreSQL, sem transferir perfis individuais para o cálculo Python. backend/test_api.py verifica ausência de resposta, privacidade e filtros. Ruff e 40 testes aprovados. O JSON ordenado de 22 recortes coincidiu antes e depois, com 13 comandos SQL na leitura completa.

Três rodadas de ./dev volume por versão no mesmo ambiente. Mediana dos p95 do painel de 1.332 para 870 ms e do filtro de 507 para 340 ms. A consulta SQL das séries teve mediana de 175,2 e 102,3 ms nas leituras instrumentadas. Uma rodada nova teve p95 de 1.671 ms no painel, acima das anteriores. A variabilidade exige mais observações antes de definir capacidade. A busca não foi alterada nesta etapa.

## Revisão 016 — consulta de processos

backend/api.py, tracking.py, migrations/versions/case_search.py e volume_check.py passam a considerar fase, etapas, acentuação e ordem da consulta. Corrigido o desfecho antecipado de processos recentes nos indicadores e nas listagens. Decisões de privacidade e reprodução em docs/migracao.md. backend/test_api.py e compare_reference.py cobrem a nova regra. Passaram 42 testes e a comparação de 180 processos em dez campos, oito recortes e 20 pesquisas com o código de referência. Próximo passo é validar a integração das telas e a restauração após a migração.

## Interface de Processos e validação integrada

web/src/main.tsx, Guide.tsx, client.ts e useCaseSearch.ts exibem fase, etapas e última movimentação, permitem ordenar a consulta do gestor e mantêm a busca do paciente no navegador. web/e2e/navigation.spec.ts e portals.spec.ts verificam ordenação, paginação, pesquisa sem acentos e ausência de solicitações municipais pelo paciente.

Build, Oxlint, oito Vitest, 13 jornadas Chromium e uma protegida passaram. Repetidas as duas jornadas de gestor e paciente com as novas verificações a 390 e 1440 px. Revisão da captura móvel com 66 resultados para sentenca. Axe nas páginas testadas sem violações detectadas. Ruff, pip check, pip-audit e npm audit aprovados. Os 22 recortes permaneceram idênticos. Carga local de 80 consultas com p95 de 165 ms. O ensaio de 18 mil processos passou, com p95 do painel de 1.892 ms concorrendo com o navegador, sem comparação direta com rodadas isoladas.

Restauração protegida com 181 processos aprovada. A primeira comparação da demonstração divergiu durante gravações do navegador. Repetida em repouso conforme README, confirmou as 14 tabelas e 180 processos. Próxima melhoria é identificar tabelas divergentes sem expor conteúdo e ler seus totais no mesmo instante.

## Diagnóstico de restauração

scripts/backup_demo.py agora calcula os totais e resumos das 14 tabelas em uma única instrução por banco. O teste continua exigindo ausência de gravações entre a cópia e a conferência. A cópia anterior foi rejeitada com divergência em audit e ticket, compatível com a criação de relato durante a suíte. A mensagem indica apenas as tabelas. Ruff, ./verify-restore e ./verify-access passaram novamente com 180 e 181 processos respectivamente.

Para retomar, seguir README e rodar ./dev test, ./dev volume e ./verify-access em sequência. Com ./dev ativo, executar as jornadas web antes de ./verify-restore. Priorizar comparação das próximas ações do paciente e revisão visual das demais telas, incluindo navegação móvel. Prosseguir com análise de inferência nos filtros e homologação isolada quando houver infraestrutura e autorização. Permanecem pendentes validação humana de acessibilidade e regras institucionais. Nenhum dado real ou publicação em produção.

## Coordenação das verificações com PostgreSQL

Uma segunda execução de ./dev test iniciada antes da limpeza da primeira encontrou dashjus_test ainda existente. dev e verify-access agora adquirem o mesmo bloqueio flock no diretório do repositório antes de usar o banco descartável. README.md descreve a dependência e o limite por cópia local. Nenhum banco pré-existente é removido para obter o bloqueio.

Validação com três comandos iniciados com um segundo de intervalo. Passaram em sequência 44 testes Python, ensaio com 18 mil processos e jornada protegida com segundo fator e restauração de 181 processos em 14 tabelas. O ensaio de volume teve p95 de 1.306 ms para painel, 893 ms para filtro e 139 ms para busca durante outros testes de navegador. Manter a restauração da demonstração fora da janela de escrita.

## Próximos passos do paciente

backend/tracking.py e stages.py distinguem a etapa prevista do estado atual. A previsão de realização de cirurgia não confirma atendimento. web/src/main.tsx e client.ts exibem os passos da Justiça e da Saúde. O PDF inclui a mesma distinção. Decisões em docs/migracao.md. O comparador backend/compare_reference.py confirmou 13 campos dos 180 processos, oito recortes e 20 buscas na referência. backend/test_tracking.py, test_summary_pdf.py e web/e2e/portals.spec.ts cobrem transições e comunicação.

Passaram 44 testes Python, oito Vitest, 13 jornadas da demonstração e a jornada protegida. Capturas conferidas a 390 e 1440 px, com axe nas telas testadas. A extração com pdftotext dos 180 resumos confirmou uma página por processo e os textos esperados. Build, Ruff, Oxlint, pip check e auditorias de dependências passaram. Carga local de 80 consultas com p95 de 200 ms e restauração confirmada em 14 tabelas com 180 processos. Após reinício do ambiente, conferidos os registros finais da execução. Próximo passo é revisar navegação móvel e privacidade dos filtros. Acessibilidade humana, homologação e validação institucional continuam pendentes.

## Navegação móvel

web/src/main.tsx e style.css mantêm a barra horizontal e acrescentam um menu expansível até 800 px. A marca e o botão de saída ocupam colunas separadas com texto ampliado. web/e2e/navigation.spec.ts verifica as 11 opções, Enter, Tab, Escape, foco, visibilidade da seleção e axe no menu. Conferidas capturas de 320 px em tamanho normal e ampliado. Passaram build, Oxlint, oito Vitest e 14 jornadas Chromium. Próximo passo é reduzir inferência entre filtros sobrepostos no modo protegido.

## Perfis no modo protegido

backend/api.py e distributions.py restringem os indicadores socioassistenciais e o gráfico de sexo à visão municipal completa no modo protegido. A comparação entre consultas com diferença de uma pessoa poderia revelar respostas mesmo em grupos com cinco integrantes ou mais. web/src/Analytics.tsx explica a restrição e como retornar ao conjunto municipal. A demonstração sintética mantém o comparativo com PETSUS. docs/privacidade.md registra as diferenças, os riscos remanescentes e a ordenação da busca.

backend/test_api.py testa idade, demanda e urgência. web/e2e/access.spec.ts valida a aplicação e a limpeza de filtro com segundo fator. Passaram 44 testes Python, oito Vitest, 14 jornadas Chromium e uma protegida, build, Ruff e Oxlint. Conferidos os 180 processos, 13 campos, oito recortes, 20 buscas e restaurações com 180 e 181 processos. As 80 consultas com compilação Docker simultânea tiveram p95 de 560 ms. Repetir em repouso. Restam avaliação dos outros agregados e exportações, revisão humana de acessibilidade e homologação institucional.

## Verificação do pacote Docker e da sessão anônima

.dockerignore exclui os utilitários de carga, volume e comparação. backend/load_check.py confirma a demonstração antes de criar a sessão e usa apenas a porta local 8000 ou 8080. web/e2e/security.spec.ts verifica o bloqueio de consulta anônima, cabeçalhos de privacidade e, no contêiner, a política de segurança do HTML. README.md e docs/validacao.md detalham a reprodução.

A imagem reconstruída rodou com usuário 10001, raiz somente leitura, todas as capacidades removidas e sem novos privilégios. Confirmada a ausência dos três utilitários. Passaram 15 jornadas no Chromium contra o contêiner e o teste de cabeçalhos via Vite. Ruff e Oxlint aprovados. Com ambos os servidores disponíveis na mesma amostra, foram feitas leituras sequenciais por destino após o navegador. O p95 de 80 consultas com oito trabalhadores foi 726 ms no contêiner e 648 ms na API de desenvolvimento. A variação entre rodadas impede estimar capacidade. A restauração confirmou 14 tabelas e 180 processos, sem estado temporário. Contêiner da aplicação parado após a verificação, com o desenvolvimento local mantido.

Retomar pelo README. Priorizar supressão nas exportações e agregados restantes, testes com leitor de tela e revisão das demais telas do legado. Não houve execução remota do GitHub Actions nem homologação institucional. Manter somente dados fictícios.

## Inicializadores da demonstração

Iniciar.cmd e Parar.cmd usam Docker Desktop e PowerShell no Windows. Iniciar.command e Parar.command chamam stack no Linux e macOS. README.md, LEIA-ME.txt e .gitattributes documentam a instalação, a preservação da senha local e as terminações de linha. Validada a sintaxe Bash. No Linux, a inicialização real confirmou os dois serviços saudáveis. A abertura gráfica foi simulada por uma consulta HTTP ao endereço recebido, com resposta de demonstração aberta. Parar.command encerrou os dois serviços. ZIP verificado sem arquivos .env, bancos, planilhas ou backups, com CRLF nos comandos Windows e permissão de execução nos arquivos .command. Falta executar nativamente em Windows e macOS. Não usar dados reais.

## Exportações e proteção dos agregados por demanda

backend/api.py calcula as linhas publicáveis municipais antes de selecionar a demanda no modo protegido. A prévia e os dois formatos de download compartilham a regra. Filtros adicionais retiram os links e a API rejeita a exportação direta. O painel também protege seleções explícitas de categorias ocultas e restringe séries de custo, volume, quartis, itens e dados de medicamentos. backend/distributions.py resolve empates de população pelo nome. Antes, inverter a ordem de grupos com oito, oito e três pacientes trocava a categoria exibida entre gráfico e tabela.

backend/test_exports.py reproduz as seis permutações e o cenário de 3, 10 e 17 pessoas no PostgreSQL. A primeira execução ampliada identificou a região ausente no gestor fictício do teste. Corrigida a fixture e repetida a suíte. backend/test_api.py cobre os dois formatos e combinações de filtros. web/src/Analytics.tsx orienta como reabilitar os downloads e web/e2e/access.spec.ts cobre o fluxo com segundo fator. Oxlint apontou o uso de role=status, substituído pelo elemento output. Decisões e critérios de teste em docs/privacidade.md e docs/validacao.md.

Validação local com 46 testes Python, oito Vitest, 15 jornadas Chromium na demonstração e uma protegida. Após o ajuste final de agregados, repetidos os testes de exportação, quartis e cabeçalhos, a jornada protegida e ambas as restaurações de 14 tabelas (180 e 181 processos). Build, Ruff, Oxlint, pip check, pip-audit e npm audit aprovados. Mantido o aviso de depreciação de TestClient com httpx. Comparação da demonstração com PETSUS confirmada para 180 processos, 13 campos, oito recortes e 20 buscas. O ensaio local de 80 consultas teve p95 de 411 ms com outra suíte em execução.

Retomar pelo README. Revisar diferenças entre totais de períodos próximos, demais dimensões, custos e alterações temporais. Validar com leitor de tela e conferir os inicializadores em Windows e macOS quando disponíveis. Não há homologação, autorização para dados reais ou liberação para produção.

## Proteção de períodos no painel

backend/filters.py e api.py exigem meses completos no modo protegido e verificam as células mensais publicáveis do município antes de liberar o período. A comparação diária entre 03/05 e 04/05/2025 na demonstração permitia deduzir R$ 4.695 de um processo com 30 pessoas em ambos os recortes. Mantida a simulação diária para reproduzir o legado. No modo protegido ambas as consultas retornam apenas o aviso. A regra também bloqueia intervalos que incluam meses sujeitos à supressão complementar.

web/src/main.tsx e Analytics.tsx aplicam o seletor mensal a todas as páginas analíticas, inclusive Andamento. backend/test_api.py e web/src/Analytics.test.tsx cobrem a diferença diária, o mês completo, os limites de fevereiro e o desempate de grupos. docs/privacidade.md e docs/validacao.md registram o alcance da medida e seus limites. Passaram 48 testes Python, nove Vitest, build, Ruff, Oxlint e auditorias de dependências. O comparativo com PETSUS confirmou 180 processos, 13 campos, oito recortes e 20 buscas. As 80 leituras tiveram p95 de 1.134 ms em ambiente com outras tarefas. Repetir em repouso.

Em web/e2e/access.spec.ts o seletor inicial não distinguia o cartão de custo do cabeçalho da tabela. Corrigido o escopo e acrescentadas asserções para o valor completo, limpeza dos campos e acessibilidade do aviso. Corrigido também o fechamento JSX do parágrafo. Durante a execução simultânea de duas suítes, a verificação mensal passou mas a jornada atingiu 30 s ao revisar permissões. Repetir isoladamente.

Validação final da etapa de períodos. As 15 jornadas de demonstração passaram. Em seguida, ./verify-access passou em execução isolada, com jornada de 18,8 s e sem aumentar o limite de tempo. O Chromium confirmou o aviso, a descrição acessível e o retorno do total de R$ 265.612,50. Ambas as restaurações confirmaram 14 tabelas idênticas com 180 e 181 processos respectivamente. Repetido o ensaio de 80 consultas após a suíte com p95 de 744 ms. Valores locais não estimam capacidade de produção.

Próxima etapa sugerida é avaliar diferenças entre versões de lotes e entre faixas etárias, além da validação assistiva humana. Executar ./dev test e ./verify-access em sequência e evitar duas suítes Chromium simultâneas. Continuam pendentes homologação e validação institucional. Não houve contato com dados reais.

## Proteção de faixas etárias

backend/api.py aplica faixas completas de dez anos no modo protegido. As décadas devem ser publicáveis antes do filtro e o complemento não pode conter uma a quatro pessoas. A amostra de Vila Aurora permitia deduzir R$ 7.222,50 de uma única pessoa ao mudar a idade mínima para 20. A primeira versão informava o bloqueio etário em uma demanda já oculta. O teste de exportação detectou a diferença e a consulta passou a priorizar a supressão municipal. backend/test_api.py e test_exports.py verificam os limites, custos e combinação de filtros.

web/src/main.tsx e Analytics.tsx oferecem seletores de décadas no modo protegido e conservam anos individuais na demonstração. docs/privacidade.md e docs/validacao.md descrevem o procedimento. Passaram 50 testes de backend, Ruff, Oxlint, build, nove Vitest e a jornada protegida em web/e2e/access.spec.ts com restauração de 181 processos. Próxima etapa é reduzir a exposição dos custos entre importações consecutivas.

## Revisão 017 — atualização dos indicadores entre lotes

backend/migrations/versions/analytics_release.py, imports.py e api.py separam a consulta individual da publicação estatística. Mantidos os registros já publicados. Novos processos protegidos aguardam cinco pessoas distintas com mesma demanda, mês e município. A rotina agrupa cargas pendentes e registra a liberação na auditoria. Um bloqueio por município coordena a leitura das métricas e a atualização. README.md, docs/migracao.md e docs/privacidade.md explicam as diferenças de totais, os limites e a retomada. Grupos pequenos podem aguardar indefinidamente. A regra é local, sem homologação.

backend/test_batches.py verifica que quatro pessoas, uma delas com dois processos, não alteram as métricas nem o CSV. Com a quinta pessoa, entram seis processos e R$ 60. As demais demandas, meses e municípios não entram nesse grupo. A primeira execução encontrou a cota de downloads compartilhada com outra jornada. O cenário passou a usar uma conta sintética exclusiva e verifica o status HTTP, mantendo os limites intactos. Passaram 51 testes Python.

web/src/Analytics.tsx e Import.tsx orientam sobre a defasagem. web/e2e/access.spec.ts e web/playwright.config.ts validam o painel após a carga. Corrigida a URL base de requisições do Playwright que apontava ao Vite na jornada protegida. scripts/backup_demo.py confirma a pendência após restaurar. Passaram a jornada protegida, a restauração de 14 tabelas e 181 processos, nove Vitest, build, Ruff, Oxlint, pip check e auditorias npm e Python. Comparativo com o PETSUS em 180 processos, 13 campos, oito recortes e 20 buscas. Captura da faixa etária protegida revisada no Chromium.

As 15 jornadas Chromium da demonstração e a restauração de 180 processos passaram. No ensaio de 18 mil processos e quatro trabalhadores, p95 de 4.755 ms no painel, 1.834 ms no filtro e 204 ms na busca com outras verificações simultâneas. Na repetição isolada foram 2.017, 643 e 193 ms respectivamente. A consulta das séries segue a mais cara, com 313 ms na leitura instrumentada. Uma única rodada isolada não estabelece capacidade.

Retomar pelo README. Avaliar plano de execução das séries, comportamento sob cargas concorrentes e inferências entre subgrupos de uma atualização. Permanecem pendentes revisão humana com leitor de tela, validação dos inicializadores no Windows e macOS e homologação institucional. Dados exclusivamente sintéticos, sem publicação em produção.
