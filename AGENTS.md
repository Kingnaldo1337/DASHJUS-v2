# DASHJUS 2.0 — Instruções de desenvolvimento

## Objetivo

Migrar integralmente a aplicação PETSUS/DASHJUS existente,
desenvolvida em Streamlit, para uma arquitetura web
convencional, escalável, segura e de fácil manutenção.

Repositório original de referência:
https://github.com/Kingnaldo1337/PETSUS

Preservar o repositório original.
Implementar alterações exclusivamente no DASHJUS-v2.

## Arquitetura

- Frontend: React + TypeScript + Vite.
- Backend: Python + FastAPI.
- Banco de dados: PostgreSQL.
- ORM: SQLAlchemy.
- Migrações: Alembic.
- Gráficos: Plotly.
- Infraestrutura: Docker e Docker Compose.
- Integração contínua: GitHub Actions.
- Arquitetura inicial: monólito modular com API REST.

## Preservação do sistema existente

Antes de implementar, analisar todo o projeto original.

Preservar ou melhorar:

- Identidade visual e navegação.
- Portal do paciente.
- Portal do gestor.
- Gestão interna.
- Gráficos, indicadores e filtros.
- Acompanhamento judicial e de saúde.
- Geração de relatórios em PDF.
- Feedback e auditoria.
- Acessibilidade e VLibras.
- Regras de negócio validadas.
- Responsividade em computadores e celulares.

Não eliminar funcionalidades sem justificativa documentada.

## Segurança e privacidade

- Adotar privacy by design e security by design.
- Utilizar exclusivamente dados sintéticos no desenvolvimento.
- Nunca versionar credenciais, arquivos .env ou dados reais.
- Separar ambientes de desenvolvimento, homologação e produção.
- Impedir acesso de pacientes a registros de terceiros.
- Implementar permissões por perfil e município.
- Validar todas as permissões no backend.
- Implementar autenticação multifator e sessões seguras.
- Proteger senhas com algoritmos modernos de hash.
- Implementar rate limiting.
- Proteger contra SQL Injection, XSS e CSRF.
- Minimizar dados pessoais em respostas, logs e exportações.
- Implementar auditoria de operações relevantes.
- Implementar backups e testes de restauração.
- Isolar completamente o modo demonstrativo.
- Não enviar dados pessoais ou clínicos a serviços de IA.
- Não utilizar dados sintéticos para decisões reais.
- Documentar requisitos institucionais pendentes da LGPD.

Não declarar conformidade integral com a LGPD sem
validação institucional e jurídica.

## Testes obrigatórios

Backend:

- Pytest.
- Testes unitários e de integração.
- Testes da API.
- Testes com PostgreSQL real de desenvolvimento.
- Testes de autenticação e autorização.

Frontend:

- Vitest.
- React Testing Library.
- Playwright.
- Testes responsivos e de acessibilidade.

Segurança e qualidade:

- Auditoria de dependências.
- Verificação de tipos.
- Linters.
- Testes de isolamento de dados.
- Testes de carga.
- Testes de recuperação de backups.

Não marcar uma funcionalidade como concluída sem
evidência de validação.

Se um teste falhar, investigar e corrigir sua causa.
Nunca remover ou enfraquecer testes apenas para aprová-los.

## Fluxo de trabalho

1. Ler AGENTS.md e PROGRESS.md.
2. Identificar a etapa atual.
3. Analisar os arquivos existentes.
4. Implementar alterações em pequenas etapas.
5. Executar os testes pertinentes.
6. Revisar o código e corrigir problemas.
7. Atualizar PROGRESS.md com evidências.
8. Registrar alterações em commits organizados.
9. Continuar para a próxima etapa quando possível.

Trabalhar com autonomia nas decisões técnicas rotineiras.

Solicitar intervenção humana somente quando houver
bloqueios, falta de acesso, decisões institucionais,
custos financeiros ou riscos relevantes.

Não publicar em produção, realizar migrações destrutivas
ou conectar dados reais sem aprovação específica.

Não modificar a branch principal do projeto original.

## Continuidade

Manter PROGRESS.md atualizado ao concluir cada etapa.

O arquivo deve registrar:

- Funcionalidades implementadas.
- Arquivos modificados.
- Testes executados e seus resultados.
- Problemas encontrados.
- Decisões técnicas.
- Pendências.
- Próximos passos.

Caso haja interrupção ou limite de execução, preservar
as alterações e documentar como continuar.

## Critérios de conclusão

O sistema somente será considerado tecnicamente pronto quando:

- Todas as funcionalidades previstas estiverem implementadas.
- Os testes obrigatórios estiverem aprovados.
- Não houver falhas críticas conhecidas de segurança.
- O frontend e o backend estiverem integrados.
- O PostgreSQL estiver funcionando corretamente.
- A documentação estiver atualizada.
- O ambiente de homologação estiver operacional.
- As limitações e pendências estiverem explicitadas.

A liberação para uso com dados reais dependerá
também de validação humana e institucional.
