# Como contribuir

Obrigado pelo interesse. Este repositório é **público** e o sistema lida com **dados previdenciários**. As regras abaixo existem para proteger pessoas reais e a qualidade jurídica das respostas.

## Regras de ouro

1. **Nenhum dado real** no repositório, em issues, PRs, prints ou logs: nada de CNIS, CPF, NIT, nomes, PDFs ou planilhas de clientes. Use apenas dados sintéticos rotulados.
2. **Nenhum segredo** no código. Use `.env` (ignorado pelo git) a partir do [.env.example](.env.example).
3. **Corpus 100% oficial.** Não adicione lei, jurisprudência ou estatística que não venha de fonte oficial registrada em [config/fontes.yaml](config/fontes.yaml).
4. **Não contorne bloqueios** de portais: CAPTCHA, login, robots.txt, limites de requisição.
5. **IA auxiliar nunca aprova o próprio código** e nunca recebe documentos reais ou segredos ([docs/uso-de-ia.md](docs/uso-de-ia.md)).

## Rotina de trabalho

- **Sprints de 7 dias**; dias 43–45 reservados para a entrega ([roadmap](docs/roadmap.md)).
- **Uma tarefa por vez por pessoa.** Cada tarefa vira uma issue (modelo "Tarefa").
- **PR pequeno**, de preferência até ~400 linhas alteradas, com uma única tarefa.
- **Revisão cruzada**: outra pessoa revisa e aprova. Ninguém faz merge do próprio PR sem revisão.
- **Demo semanal** no fim de cada sprint, mostrando a evidência executável de cada tarefa concluída.

### Definição de pronto

Uma tarefa só termina com:

1. **Evidência executável**: comando ou demo que o revisor roda e vê funcionando;
2. **Teste automatizado** cobrindo o comportamento;
3. **README curto** do módulo: o que faz, como rodar, limitações;
4. CI verde e revisão aprovada.

## Fluxo

```bash
git switch -c tipo/descricao-curta      # ex.: feat/ingestao-ec103
# ... trabalho ...
pre-commit run --all-files
python -m pytest
git commit -m "feat(ingestao): baixa EC 103/2019 com hash e snapshot"
git push -u origin feat/ingestao-ec103
```

- Commits no padrão [Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/): `feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `ci`, `security`.
- O pre-commit **bloqueia commit direto na `main`**.

## Ambiente

Requisitos: Python 3.11+, Git. Docker e Docker Compose a partir da Sprint 1.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pre-commit install
```

O pre-commit roda: gitleaks, ruff, bloqueio de CPF/NIT e documentos, validação do registro de fontes, detecção de chave privada e de arquivo grande.

## Dados de teste

- Fixtures ficam em `tests/fixtures/sintetico/`.
- Arquivos de texto precisam conter o marcador `DADOS SINTETICOS`; binários precisam do prefixo `sintetico_` no nome.
- Use identificadores `SINT-000001` no lugar de CPF/NIT. Um CPF "inventado" com dígito verificador válido pode pertencer a uma pessoa real, e o verificador o bloqueia.
- Falso positivo do verificador: adicione `pii:ignore` na linha e explique no PR. O revisor precisa confirmar.

## Regras previdenciárias

Toda regra de negócio (carência, tempo de contribuição, regras de transição da EC 103/2019, cálculo de salário de benefício etc.):

- cita o dispositivo legal e a fonte registrada;
- tem teste com caso sintético;
- recebe o rótulo `validacao-juridica` no PR e só vale para uso real depois de validada por profissional habilitado.

## Código de conduta

Ao participar, você concorda com o [Código de Conduta](CODE_OF_CONDUCT.md).
