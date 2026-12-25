# DASHJUS-v2
Nova arquitetura web da plataforma DASHJUS.

Para iniciar a demonstração com Docker Desktop, extraia o pacote e abra `Iniciar.cmd` no Windows ou `Iniciar.command` no macOS e Linux. Consulte [LEIA-ME.txt](LEIA-ME.txt) para instalação, parada e atualização.

## Desenvolvimento local

Demonstração exclusiva com dados sintéticos. Requer Python 3.12, Node 24 LTS, Docker Compose, OpenSSL, Bash, flock (util-linux) e Chromium em /usr/bin/chromium. Execute na raiz.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/pip install -r backend/requirements.txt -c backend/requirements.lock
npm --prefix web ci
./dev test
./dev
```

Abra http://127.0.0.1:5173 no próprio computador de desenvolvimento. O Vite encaminha /api ao Uvicorn na porta 8000. PostgreSQL usa a porta local 55433 e o volume demo. O script cria .env.demo e .env.key com permissões privadas, aplica Alembic e insere a amostra de forma idempotente. Guarde as chaves localmente. Não abra portas públicas. Pare com Ctrl+C.

### Autenticação local opcional

O comando padrão abre a seleção de perfis fictícios sem senha. Para testar autenticação, pare a aplicação, execute `./dev invite gestor` e depois `DJ_MODE=protected ./dev`. Use o identificador gestor, escolha ativação por convite e transfira o conteúdo de .env.invite-gestor localmente ao formulário. Use apenas senha de teste. Cadastre a chave exibida em um autenticador TOTP. O convite expira em 15 minutos e só funciona uma vez. Remova o arquivo de convite após usar. Repita para paciente ou para recuperar acesso com autorização do administrador local. A recuperação substitui o segundo fator e encerra sessões anteriores. O modo protegido usa o projeto Compose dashjus-protected com banco independente na porta 55434 e senha própria em .env.protected. Ele contém a mesma amostra artificial inicial, rejeita sessões de demonstração e desativa o seletor. Nunca o use para dados reais. As contas com sufixo 2 são reservadas para testes.

### Verificações

Em outro terminal, com a aplicação ativa:

```bash
.venv/bin/ruff check backend
npm --prefix web run lint
npm --prefix web run build
npm --prefix web test
npm --prefix web run e2e
npm --prefix web audit
.venv/bin/python backend/load_check.py
./verify-restore
./verify-access
```

Os comandos `./dev test`, `./dev volume` e `./verify-access` compartilham o PostgreSQL descartável dashjus_test. O flock no diretório do repositório faz cada comando aguardar o anterior até a limpeza. A exclusão vale para esta cópia local. Evite usar outras cópias com o mesmo projeto Docker simultaneamente. A comparação de backup da demonstração exige que as gravações no navegador tenham terminado.

Execute o E2E em modo de demonstração. Para parar o banco mantendo o volume, execute `DJ_PASSWORD=$(cat .env.demo) docker compose stop`.

Consulte AGENTS.md, PROGRESS.md e docs/migracao.md antes de contribuir. O diagnóstico .devcheck não faz parte da aplicação.

Execute os testes em série. Tanto `./dev test` quanto `./verify-access` criam um banco temporário dashjus_test e encerram a execução se ele já existir. O segundo comando compila o cliente, inicia o modo protegido na porta local 8011 e exercita ativação MFA e suspensão em Chromium. Para cadastro manual, entre como gestor no modo protegido e use Gestão interna. Apenas contas do próprio município podem ser administradas. Emita o convite com `./dev invite IDENTIFICADOR`.

## Aplicação completa em Docker

Em Linux com Docker Compose e BuildKit, use `./stack` para compilar o cliente, executar Alembic, inserir a amostra e servir React e FastAPI na porta local 8080. O perfil full reutiliza o banco sintético da execução local. Use apenas um modo por vez. O build utiliza o conjunto de autoridades certificadoras do sistema se disponível, montado somente durante a instalação. A aplicação roda sem privilégios e com sistema de arquivos somente leitura.

Teste o contêiner com `DJ_STACK=1 npm --prefix web run e2e` após instalar as dependências de teste na máquina. Em seguida, execute `DJ_STACK=1 .venv/bin/python backend/load_check.py` para medir a porta 8080. Sem DJ_STACK, o ensaio usa a porta de desenvolvimento 8000. Os dois destinos ficam restritos a loopback e exigem a demonstração aberta. Encerre com `./stack stop` (também interrompe o banco local). Este perfil é exclusivo de demonstração. Leia [limites e revisão de privacidade](docs/privacidade.md).

Use `DJ_MODE=protected ./dev stop` para encerrar o banco protegido. Cada projeto Compose tem seu próprio volume. As credenciais e sessões de um modo não dão acesso ao outro. A máquina atual deve permanecer restrita ao desenvolvimento sintético.

### Importação sintética

Na Gestão interna do modo protegido, baixe o modelo .xlsx e use a aba base_processos. Mantenha os títulos de todas as colunas. Identificadores de processo de 181 a 999999 devem ser inéditos. Use apenas o paciente fictício indicado, o município e a idade correspondentes ao modelo. A referência é 31/12/2025. O limite é 4 MB e 10 mil linhas. A ferramenta valida o lote inteiro antes da gravação em transação. Não há suporte a documentos clínicos, identificadores reais ou fórmulas. Apenas campos necessários ao cenário local são incorporados. A integração institucional permanece pendente.

A partir da revisão 017, a consulta individual de processos aceitos é imediata no modo protegido. Para entrar em indicadores e exportações, os novos processos aguardam um grupo de pelo menos cinco pessoas distintas do mesmo município, demanda e mês de ajuizamento. A amostra de uma linha permite testar o estado pendente. Consulte [as regras e limitações](docs/privacidade.md).

### Ensaio local de recuperação

Com a demonstração sem escritas concorrentes, execute `./verify-restore`. O script grava uma cópia Fernet em .backups, imprime o caminho e restaura em banco descartável. Repita com `./verify-restore .backups/ARQUIVO.fernet`. A comparação exige a mesma versão dos dados atuais, inclusive auditoria e 180 processos. Sessões, convites e contadores de tentativas devem voltar vazios. O banco ativo permanece intacto. O dump cabe em memória apenas para a pequena amostra local.

Guarde .env.backup separado das cópias ao arquivá-las. A chave e os arquivos permanecem locais e ignorados pelo Git. Não há rotação nem exclusão automática. Este ensaio não cobre perda do host, retenção institucional ou recuperação de produção.

### Administração municipal sintética

A revisão 013 reserva a administração local de Vila Aurora a `gestor` e a de Vale Azul a `gestor2`. Apenas as contas de referência com esses vínculos recebem a permissão na migração. Gestores adicionais já existentes perdem as permissões administrativas e de importação implícitas. A carga repetida não reativa contas nem altera concessões de usuários existentes.

No modo protegido, abra Gestão interna com o administrador do município e cadastre um gestor. A conta começa sem acesso ao cadastro de usuários, aos eventos administrativos e à importação. Emita o convite local conforme o procedimento de ativação. Use **Autorizar importação** para liberar o modelo e a carga do Excel sintético. **Revogar importação** remove essa permissão. O servidor reavalia o vínculo nas requisições seguintes, mesmo que o formulário continue aberto. Reabra Gestão interna para atualizar a tela. A suspensão encerra as sessões e apaga a concessão. Reativar exige nova autorização de importação.

A demonstração aberta continua sem edição de contas nem importação. Não há transferência de município nem criação de administradores pelo navegador. A designação institucional de administradores, a substituição de titulares e a política de revisão periódica continuam pendentes.

### Histórico e conferência

Na Gestão interna do modo protegido, o histórico reúne dez tentativas por página, das mais recentes às mais antigas. O administrador vê o município inteiro. Quem recebeu a permissão de importar vê apenas seus envios. Datas e horas usam America/Fortaleza. A planilha e o nome do arquivo não são armazenados. Lotes aceitos têm uma impressão digital interna para identificação. Rejeições por formato, duplicidade e vínculo mostram zero registros importados. Envios bloqueados antes do processamento, inclusive por cota, não são lotes.

Para um lote aceito, o administrador abre **Conferir lote**, registra o resultado em 10 a 2.000 caracteres e confirma a verificação da origem, período, volume e amostra. Use apenas exemplos fictícios, sem dados pessoais ou clínicos. A última nota fica visível ao administrador e as anteriores permanecem no banco. O importador delegado vê apenas a situação e a data da conferência. O registro humano não altera processos. O histórico começa com a migração 014.

### Planejamento municipal

Em Gestão interna do ambiente protegido, o administrador municipal pode escolher uma equipe fictícia e um intervalo de 0 a 365 dias em **Configurar revisão**. Outros gestores do município têm acesso de consulta. Zero desativa a previsão. Com um intervalo positivo e ao menos um lote aceito, o painel soma os dias à data local da última importação bem-sucedida em America/Fortaleza. Tentativas rejeitadas e notas de conferência não deslocam a previsão. A configuração não dispara importações ou mensagens e não altera a referência judicial sintética de 31/12/2025.

Se outra sessão salvar primeiro, reabra Gestão interna para consultar a versão atual antes de editar. A operação é auditada. Não insira nomes pessoais ou informações clínicas.

### Resumo individual em PDF

Em instalações anteriores à troca de ReportLab por pydyf, use um ambiente virtual novo com os arquivos de dependências atuais. Instalar por cima de um ambiente antigo pode deixar o Pillow anterior instalado. Instale também Poppler (`poppler-utils` em Debian ou Ubuntu) para a verificação de texto do PDF com `pdftotext`. O serviço gera os resumos sem ferramentas de sistema externas.

Os textos do resumo são gerados pelo servidor para a amostra sintética em português. O documento usa Helvetica padrão e WinAnsi. O suporte a outros alfabetos, fontes incorporadas e validação PDF/UA continua pendente.

O comando `./verify-access` também restaura o banco descartável do fluxo protegido após encerrar o servidor de teste. Ele verifica o lote, as quatro duplicidades, a conferência, a configuração municipal e a auditoria. A cópia cifrada e a chave desse ensaio ficam apenas em memória. O teste confirma a rejeição de uma cópia truncada e a ausência de sessões, convites e contadores no banco restaurado. Os dois bancos temporários são removidos ao final. Esse ensaio não testa custódia externa nem recuperação das chaves de MFA após perda do ambiente.

### Ensaio com mais processos

Após instalar as dependências locais, execute `./dev volume` em série com os demais ensaios. O comando exige que o nome dashjus_test esteja disponível, cria um banco descartável e replica a amostra sintética com identificadores distintos. São 18 mil processos, seis mil pessoas e dois municípios. As projeções analíticas são copiadas para medir as leituras, sem simular uma carga clínica, gerar novas movimentações ou representar a diversidade de dados reais.

O teste usa FastAPI TestClient, PostgreSQL e quatro trabalhadores. Faz aquecimento, mede as cinco consultas SQL mais demoradas de uma leitura e executa 20 requisições por cenário. Compara a visão municipal, o filtro Exame e a página 100 da busca. Os valores p50 e p95 são locais. Não incluem a rede do navegador, a renderização nem a autenticação institucional. Não comparar diretamente com as 80 requisições HTTP de backend/load_check.py.
