# Política de segurança

O PrevIntel-AI é desenvolvido em repositório público e, quando em uso, processa dados previdenciários, que são dados pessoais. Levamos vulnerabilidades e vazamentos a sério.

## Como reportar uma vulnerabilidade

**Não abra issue, discussão ou PR público.**

Use o reporte privado do GitHub: aba **Security → Report a vulnerability** ([link direto](https://github.com/pedrovi35/PrevIntel-AI/security/advisories/new)).

Inclua:

- descrição do problema e impacto possível;
- passos para reproduzir, **somente com dados sintéticos**;
- commit ou versão afetada.

**Nunca envie dados pessoais reais** (CNIS, CPF, NIT, nomes, documentos), nem no reporte privado. Se a falha envolver dados reais, descreva o tipo de dado, não o conteúdo.

## O que esperar

Este é um projeto em fase de MVP, mantido por uma equipe pequena. Trabalhamos com melhor esforço:

| Etapa | Meta |
|---|---|
| Confirmação de recebimento | até 5 dias úteis |
| Avaliação inicial e severidade | até 10 dias úteis |
| Correção ou mitigação | conforme a severidade, com aviso ao autor do reporte |

Damos crédito a quem reportar, se a pessoa quiser.

## Versões suportadas

Apenas a branch `main`. Ainda não há versões publicadas.

## Escopo

Dentro do escopo:

- código deste repositório (pipelines, API, agentes, interface);
- configuração de CI/CD e dos serviços locais (Docker Compose);
- vazamento de segredos ou dados pessoais no repositório ou nos logs de CI;
- injeção de prompt que faça o sistema ignorar a política de abstenção, inventar citação ou enviar dados para fora do ambiente local.

Fora do escopo:

- portais e APIs de terceiros (Planalto, INSS, CNJ etc.): reporte ao órgão responsável;
- vulnerabilidades em dependências já públicas, sem exploração específica neste projeto (o Dependabot cuida delas);
- ataques que exigem acesso físico à máquina onde o sistema roda.

## Encontrou um segredo ou dado pessoal no repositório?

1. Reporte pelo canal privado acima, indicando arquivo e commit (sem copiar o conteúdo).
2. Os mantenedores revogam a credencial **antes** de qualquer limpeza de histórico. Apagar o commit não basta: o conteúdo pode já ter sido copiado.
3. Dados pessoais vazados seguem o procedimento de incidente da LGPD descrito em [docs/governanca-de-dados.md](docs/governanca-de-dados.md#incidentes).

## Controles em vigor

- **gitleaks** (pre-commit e histórico completo no CI), com regras para chaves de Groq, OpenRouter e Langfuse.
- **tools/check_pii.py**: bloqueia CPF/NIT válidos e documentos reais em qualquer arquivo versionado; a saída mascara os números.
- **CodeQL** (consultas `security-extended`), **Dependency Review** e **Dependabot**.
- GitHub Actions fixadas por SHA; `GITHUB_TOKEN` somente leitura; nenhum segredo nos workflows, então PRs de forks não acessam credenciais.
- Proteção da branch `main` e configurações do repositório: [docs/seguranca/configuracao-github.md](docs/seguranca/configuracao-github.md).
- Riscos e controles da aplicação: [docs/seguranca/modelo-de-ameacas.md](docs/seguranca/modelo-de-ameacas.md).
