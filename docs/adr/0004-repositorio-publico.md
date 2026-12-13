# ADR-0004: Desenvolvimento em repositório público

- Status: Aceita
- Data: 2026-12-13

## Contexto

O projeto será desenvolvido em aberto para que o público acompanhe. O domínio envolve dados pessoais e, em uso, credenciais de serviços.

## Decisão

Repositório público desde o início, com controles que tornam improvável publicar dados ou segredos por engano:

- pre-commit com gitleaks, bloqueio de CPF/NIT e documentos, bloqueio de commit direto na `main`;
- CI com gitleaks no histórico completo, CodeQL, Dependency Review e Dependabot;
- actions fixadas por SHA, token somente leitura, nenhum segredo no CI;
- canal privado para vulnerabilidades;
- configuração do repositório documentada em `docs/seguranca/configuracao-github.md`.

## Alternativas consideradas

- **Repositório privado até o MVP**: menor exposição, mas contraria o objetivo de transparência.
- **Público, só com o código "limpo" depois**: o histórico do git já teria sido exposto em algum momento; limpar depois é arriscado.

## Consequências

- Todo conteúdo, inclusive logs de CI, é público: dados reais nunca podem ser usados em testes automatizados.
- Segurança não pode depender de segredo no código (sem "segurança por obscuridade").
- A licença precisa ser definida; até lá, todos os direitos são reservados.
