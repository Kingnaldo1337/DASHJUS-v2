# Privacidade e limites operacionais

Nesta versão local, os dois municípios e todos os processos são fictícios. Nunca apontar o código para bases de atendimento. A ativação de acesso local não homologa um sistema de identidade. Não cadastrar informações pessoais nem usar as simulações para orientar atendimentos ou decisões judiciais.

## Controles verificados e limites

- O servidor aplica vínculo de paciente e município às consultas, históricos e PDFs. A base da demonstração não possui registros reais. O seletor de demonstração permite trocar de identidade e precisa estar ausente de qualquer ambiente institucional.
- O recorte analítico usa no mínimo cinco pacientes distintos e supressão complementar por série. Análises por diferença entre consultas, exportações, reidentificação indireta e quebra de sigilo por usuários internos exigem revisão independente.
- A API usa cookies HttpOnly e SameSite estrito no caminho /api, sem cache e com limite absoluto de 30 minutos e até 15 minutos de inatividade. Consultas autenticadas renovam o prazo ocioso com granularidade de 15 segundos. O navegador acompanha o prazo recebido pela API. Downloads diretos e outras abas podem renovar a sessão no servidor sem estender a exibição na aba atual. O cookie local usa HTTP em loopback. Homologação exige HTTPS, Secure, revisão institucional dos prazos, política de sessões simultâneas, trilha íntegra e testes próprios.
- Os logs de acesso do Uvicorn estão desativados. A auditoria de desenvolvimento contém identificadores internos, horário e tipo de ação. Não incluir senhas, códigos, identificadores clínicos ou conteúdo dos registros. Avaliar também logs de proxy, exceções e telemetria.
- O PDF sintético é um resumo simplificado. Antes de exportar documentos institucionais, revisar minimização, retenção e acesso a arquivos temporários. Não enviar informações pessoais ou clínicas a serviços de IA.

## Decisões necessárias antes de dados reais

| Tema | Responsável a designar | Evidência esperada |
|---|---|---|
| Finalidade, necessidade e base legal de cada tratamento, inclusive saúde | Controlador e jurídico | Registro de operações e análise dos arts. 7, 11 e 23 da LGPD |
| Direitos e transparência | Encarregado e atendimento | Aviso de privacidade acessível, identificação segura, canal e prazos |
| Compartilhamento entre municípios e operadores | Jurídico e gestores | Instrumentos de compartilhamento e matriz de acesso aprovada |
| Risco, incidentes e continuidade | Segurança e encarregado | Avaliação de impacto, plano de resposta e comunicação, RPO/RTO e simulado de restauração |
| Retenção, descarte e evidência judicial | Arquivo, jurídico e TI | Tabela de temporalidade, suspensão de descarte e política de cópias cifradas |
| Acessibilidade e recursos externos | TI e acessibilidade | Validação com usuários, revisão dos fluxos de rede de VLibras e alternativas de suporte |
| Identidade e recuperação | TI e gestores | Processo de verificação de vínculo, MFA, revogação, segregação de funções e canal de recuperação |

A avaliação institucional e jurídica está pendente. Não há declaração de conformidade integral.

## Limites de operações protegidas

Em modo protegido, cada conta compartilha entre suas sessões janelas independentes de cinco minutos. Parâmetros locais por janela incluem cinco importações, 15 modelos, 20 exportações (CSV e Excel juntos), 30 PDFs, 120 análises, 30 alterações de contas, 30 demais escritas e 300 demais leituras autenticadas. A primeira tentativa inicia a janela. O PostgreSQL registra o consumo separado da operação para contar falhas mesmo após rollback. Uma resposta 429 inclui Retry-After em segundos. A saída permanece disponível. O login mantém seus próprios limites. O seletor demonstrativo não utiliza estas cotas.

Essas cotas não evitam ataques volumétricos, requisições anônimas, inferência por diferenças ou sobrecarga antes do processamento da sessão. Dimensionamento, limites no proxy e retenção dos contadores exigem revisão antes de homologar.

## Permissões locais na revisão 013

| Operação no modo protegido | Paciente | Gestor | Gestor com importação | Administrador municipal |
|---|---|---|---|---|
| Acompanhamento individual | Apenas próprio | Municipal | Municipal | Municipal |
| Indicadores e exportações protegidas | Não | Municipal | Municipal | Municipal |
| Baixar modelo e importar amostra | Não | Não | Municipal | Municipal |
| Consultar contas e eventos administrativos | Não | Não | Não | Municipal |
| Cadastrar e suspender contas comuns | Não | Não | Não | Municipal |
| Conceder e revogar importação de outro gestor ativo | Não | Não | Não | Municipal |

O município vem da sessão autenticada. A API recusa campos administrativos extras nos comandos de conta. Concessões e revogações geram eventos com o identificador interno do alvo. A importação confirma a autorização no banco sob bloqueio compartilhado da conta antes de gravar o lote. Se uma carga já detém o bloqueio, a revogação aguarda o fim dessa transação. Ela não desfaz lotes aceitos anteriormente.

Essas atribuições cobrem somente a simulação. A possibilidade de consultar processos individuais e responder a relatos como gestor ainda depende de validação institucional de necessidade e finalidade.

## Consulta operacional sob demanda

Ao autenticar o gestor, /api/home entrega perfil, município e prazos da sessão com lista de processos vazia. Processos e Andamento usam POST /api/cases/search. O corpo aceita query (texto literal de até 100 caracteres), page (a partir de 1), ids_only (booleano) e order (recent ou number). O município é o da sessão, aplicado pelo servidor antes da busca, da contagem e da paginação. A ordenação usa a última movimentação com desempate pelo número ou somente o número crescente. Há dez registros por página. O formulário de relatos do gestor pede apenas sugestões de números quando há digitação. Pacientes continuam vendo a sua lista vinculada, sem acesso à busca municipal.

As consultas de processos e sugestões compartilham a cota local de 180 tentativas por conta em cinco minutos no modo protegido. O termo fica fora da URL. Não registrar o corpo em logs ou telemetria. Essa redução de transferência não impede um gestor de consultar as páginas sucessivamente. A necessidade de acesso nominal por atribuição e a autorização para consultar relatórios individuais precisam de definição institucional.

## Perfis e consultas sobrepostas

Uma diferença de uma pessoa entre dois recortes pode revelar uma resposta individual mesmo que todos os grupos exibidos tenham pelo menos cinco pessoas. No modo protegido, o servidor restringe a distribuição por sexo e os indicadores sociais à visão municipal sem filtros. Isso inclui SUS exclusivo, renda, deficiência e doença rara. A API mantém os limites mínimos e trata respostas ausentes como indisponíveis. Uma consulta com filtros diferentes dos padrões, mesmo que alcance a mesma população, recebe profileRestricted, indicadores nulos e a série de sexo vazia. Recortes menores que cinco pessoas continuam retornando somente protected.

A demonstração sintética preserva a exploração dos perfis filtrados para comparação com o PETSUS. O ranking clínico continua restrito à visão municipal em ambos os modos. Outros totais, faixas etárias, custos, exportações e mudanças ao longo do tempo ainda exigem avaliação de inferência. A medida não garante anonimização nem autoriza uso institucional.

## Exportações e supressão complementar

Em modo protegido, a prévia da base, o CSV e o Excel usam as mesmas linhas publicáveis. A base contém todas as demandas municipais ou uma demanda escolhida entre as linhas já publicáveis. O servidor calcula a supressão no conjunto municipal antes de selecionar a categoria. Se uma demanda desaparece por supressão, o painel também protege consultas que selecionam explicitamente essa demanda, inclusive com filtros adicionais.

A seleção isolada de uma linha não pode inverter a supressão complementar. Se só um grupo ficar abaixo de cinco pessoas, o servidor também oculta o grupo restante com menos pessoas. Empates são resolvidos pelo nome do grupo em ordem crescente, independentemente da ordenação particular do gráfico, da tabela ou do arquivo.

Filtros adicionais, inclusive datas e idade, desativam a prévia e os links no modo protegido. A tentativa direta de download recebe 403. Uma seleção permitida sem linhas publicáveis recebe 404. A demonstração aberta mantém as exportações filtradas sobre a base fictícia para comparação com PETSUS. Os gráficos com filtros sobrepostos, valores de custo, totais e mudanças históricas ainda podem permitir inferências. Não há garantia de anonimização.

No modo protegido, a lista de demandas municipais publicáveis também delimita as séries de contagem, custo, quartis e itens. Se Medicamento estiver oculto, o resumo de farmácia e as séries por componente e competência ficam indisponíveis. Consultas explícitas por componente ou competência também retornam recorte protegido nesse caso. A aplicação mantém a supressão adicional do recorte atual. A regra trata essas saídas específicas e não substitui uma revisão conjunta das demais dimensões e do acesso operacional do gestor.

## Períodos mensais

Na demonstração sintética, os dias 3 e 4 de maio de 2025 como datas finais produzem 39 e 40 processos, ambos com 30 pessoas. A diferença entre custos é o valor de um processo. Para reduzir esse risco, o modo protegido permite iniciar no primeiro dia de um mês e terminar no último dia de um mês, inclusive em anos bissextos. É possível omitir um dos limites.

A API aplica os demais filtros e o escopo municipal antes de calcular a distribuição mensal de referência, sem limites de data. Para uma seleção temporal, se algum mês com processos estiver suprimido nessa distribuição, o período inteiro fica indisponível. Isso inclui a supressão complementar. Meses vazios não acrescentam registros. O recorte ainda precisa atender ao mínimo de cinco pessoas e às restrições de demanda. As respostas bloqueadas por período contêm apenas protected e periodRestricted. A consulta sem datas mantém os controles da visão agregada.

A demonstração aberta preserva as datas diárias da referência. As regras não eliminam diferenças produzidas por mudanças em outros filtros ou pela entrada de novos lotes no mesmo mês. Revisar esses casos antes da homologação.

## Comparação de faixas etárias

Na amostra de Vila Aurora, mudar a idade mínima de zero para 20 anos exclui apenas uma pessoa de 19 anos e permite calcular seu custo acumulado pela diferença. Também torna visível uma faixa antes suprimida. Por isso o modo protegido aceita faixas inteiras de dez anos, com limites inclusivos de 0 a 119. Os campos podem ficar em branco. A API rejeita recortes parciais mesmo quando solicitados diretamente.

A API verifica primeiro se a demanda é publicável. Em seguida, calcula os grupos por década sem os limites etários, preservando o município, o período e os demais filtros. As faixas selecionadas com registros precisam estar visíveis nessa referência, inclusive após a supressão complementar. O conjunto excluído precisa estar vazio ou conter ao menos cinco pessoas distintas. Cada pessoa tem uma única idade cadastrada na amostra. Esse cálculo deve ser revisto se o modelo passar a usar idade na data de cada processo.

O painel permanece indisponível quando a seleção inclui um grupo oculto ou deixa de fora uma a quatro pessoas. Os downloads continuam restritos pela regra de exportação. A demonstração aberta mantém a seleção por ano para comparação com o PETSUS. A medida não resolve inferências entre lotes, entre outros filtros ou por acesso operacional a registros.

## Diferenças entre lotes na revisão 017

A atualização dos indicadores pode revelar o custo de um processo se a única alteração entre dois painéis for a chegada desse processo. A partir da revisão 017 os registros de novas importações protegidas começam pendentes para fins estatísticos. As consultas individuais, o histórico e os PDFs continuam seguindo as permissões operacionais e o vínculo de cada pessoa.

A liberação ocorre dentro da transação da carga e considera apenas pendências do mesmo município, tipo de demanda e mês de ajuizamento. Cinco pessoas distintas são necessárias. Processos adicionais da mesma pessoa não aumentam a contagem. Quando o grupo alcança o limite, os processos pendentes entram juntos nos indicadores e na exportação. Nova carga começa outra contagem, sem aproveitar os registros já publicados. A conferência humana do lote é independente dessa regra. Não há liberação automática por prazo.

A migração mantém as linhas anteriores já publicadas. Os dados individuais não são apagados. Cada liberação gera um evento de auditoria sem valores ou nomes. A linha do município coordena cargas concorrentes e protege as consultas de múltiplas etapas contra uma atualização intermediária. A cópia de segurança preserva a situação estatística de cada processo.

É uma regra local para testes. Grupos de baixo volume podem aguardar indefinidamente e os totais operacionais podem divergir dos analíticos. O limite não impede inferências entre subgrupos menores por idade, desfecho, valor ou outros filtros. A regra e a periodicidade exigem avaliação institucional.
