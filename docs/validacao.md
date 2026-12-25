# Roteiro de aceite da demonstração

Cada verificação exige dados fictícios e a mesma revisão da aplicação. As amostras usam 31/12/2025 como data de referência. Não substituir a carga pelo Excel original. Os testes de banco usam uma base descartável. A execução de demonstração usa a base persistente dashjus_demo. Os fluxos do navegador podem criar eventos e avaliações sintéticas.

| Área | Evidência automatizada | O que ainda precisa ser conferido |
|---|---|---|
| Indicadores | compare_reference.py, test_api.py e portals.spec.ts | Grupos complementares em consultas sucessivas, empates, recortes sem referência e arredondamentos |
| Perfis e sessões | test_api.py, access.spec.ts, portals.spec.ts | Recuperação institucional, suspensão simultânea, trilha de falhas, revisão dos prazos de inatividade e HTTPS |
| Excel | test_imports.py e access.spec.ts | Mapeamento de campos institucionais, limites operacionais, carga concorrente e validação pelo curador |
| Judicial e saúde | compare_reference.py, test_tracking.py | Eventos manuais, cancelamento, intimações e continuidade de tratamento em todos os tipos de fluxo |
| Portal do paciente | portals.spec.ts | Revisão humana de leitura simples, PDF acessível e tradução real |
| Gestão | navigation.spec.ts e access.spec.ts | Administração de municípios e permissões delegadas, edição de vínculos e política de retenção |
| Ajuda | test_api.py e portals.spec.ts | Canais institucionais, tutorial guiado e compatibilidade do VLibras no ambiente autorizado |
| Segurança | Ruff, Oxlint, npm audit, pip-audit, testes de autorização | Análise independente, gestão de segredos, auditoria externa e plano de incidentes |
| Operação | verify-restore, load_check.py e Compose | Dimensionar concorrência institucional e medir RTO e RPO com cópia cifrada externa |

## Comparação manual

1. Use a mesma data de referência e a mesma coorte nos dois sistemas. Registre versão, filtros, totais, numeradores, denominadores e resultados ausentes.
2. Confira as telas em 320, 390 e 1440 pixels. Expanda o menu, navegue com Tab, feche com Escape e confirme a volta do foco. Repita com texto ampliado. Avalie teclado, foco, ampliação, contraste, leitores de tela, redundância textual dos gráficos e navegação sem mouse.
3. Cruze dois municípios e dois pacientes fictícios. A troca de perfil deve invalidar a sessão anterior. Consulte PDF e histórico de um processo fora do vínculo e confirme a recusa.
4. Veja em separado a lista operacional e os agregados. Se uma única célula tiver menos de cinco pessoas distintas, outra célula deve ficar oculta. Não registrar dados sensíveis em capturas.
5. Valide custos com a fonte e a autoridade responsável antes de qualquer interpretação. Simulações de responsabilidade e competência não constituem orientação jurídica.
6. Registre a evidência no PROGRESS.md. Mantenha a homologação separada da demonstração e não use o script de desenvolvimento como infraestrutura de produção.

## Validação da imagem local

Com a aplicação de desenvolvimento parada, execute ./stack, depois DJ_STACK=1 npm --prefix web run e2e e DJ_STACK=1 .venv/bin/python backend/load_check.py. Execute ./verify-restore quando acabarem as gravações. A página inicial do contêiner deve restringir scripts à própria origem e impedir incorporação em quadros. security.spec.ts verifica essas diretivas, a resposta 401 sem sessão e os cabeçalhos de privacidade em respostas de sucesso e de erro. A política da página empacotada é verificada somente com DJ_STACK=1. Inspecione também o usuário sem privilégios, o sistema de arquivos somente leitura e a ausência dos utilitários de carga e comparação na imagem.

Os tempos são locais, com amostra sintética. Repita as medições sem compilação nem testes concorrentes antes de comparar versões. A amostra de 80 leituras não estima capacidade institucional.

## Conferência da base analítica protegida

1. Em uma sessão protegida de gestor, compare a prévia municipal aos arquivos CSV e Excel. Aplique apenas uma demanda. A linha deve constar na prévia municipal com os mesmos valores ou permanecer oculta.
2. Aplique idade mínima de 20 e máxima de 39 anos. A prévia deve indicar como limpar os filtros e retirar ambos os links. Requisições diretas com esse filtro devem receber 403. Limpar os filtros deve reabilitar os arquivos elegíveis.
3. Rode ./dev test para reproduzir a distribuição sintética de 3, 10 e 17 pessoas em transação revertida. As duas primeiras demandas devem permanecer ocultas inclusive na seleção isolada. Confira também o teste das seis permutações com empate.
4. A demonstração aberta continua testando a compatibilidade das exportações por recorte com dados fictícios. Para validar as restrições de sessão e a interface, execute ./verify-access.

## Período no modo protegido

1. Entre como gestor protegido na amostra inicial de Vila Aurora. Selecione maio de 2025 nos dois campos. A API deve receber 01/05/2025 a 31/05/2025 e devolver 12 processos com custo igual à série mensal.
2. Selecione também Exame e aplique os filtros. O aviso de período protegido deve substituir os cartões. Limpe a seleção e confira os campos vazios, os 90 processos e o total de R$ 265.612,50.
3. Execute ./dev test. A consulta direta ao modo protegido deve recusar períodos com limites parciais e seleções que contenham um mês oculto por supressão complementar. A demonstração aberta permite a comparação diária para fins de teste, sempre com dados fictícios.
4. No navegador com leitor de tela, confirme a leitura dos rótulos de mês, da orientação de preenchimento e do aviso de privacidade ao aplicar o filtro. Revise também a digitação no formato AAAA-MM em navegadores sem seletor mensal nativo.

## Idade no modo protegido

Na amostra original de Vila Aurora, abra Filtros avançados e selecione 20 anos como mínimo, sem máximo. Confirme o aviso e a ausência de cartões. Adicione o máximo de 39 anos e aplique novamente. São esperadas 20 pessoas e R$ 168.075,00. A seleção isolada de 40 a 49 anos deve permanecer oculta. Limpar deve restaurar os valores do município. Teste a navegação por teclado nos seletores e a leitura da orientação de dez anos.
