# PrevIntel-AI

Assistente de inteligência previdenciária: audita CNIS, responde consultas jurídicas com fundamentação em fonte oficial e gera relatório para revisão humana.

> **Aviso.** Projeto em desenvolvimento (MVP). **Não é aconselhamento jurídico** e não toma decisão jurídica sozinho. Todo resultado é um rascunho que um profissional habilitado precisa revisar. O uso com dados reais depende de validação jurídica prévia. Leia o [aviso legal](docs/aviso-legal.md).

> **Repositório público.** O código é desenvolvido em aberto. **Nunca** envie CNIS, CPF, NIT, nomes, documentos de clientes ou chaves de API em issues, PRs ou commits. Vulnerabilidades devem ser reportadas pelo canal privado descrito em [SECURITY.md](SECURITY.md).

## O que o MVP entrega (45 dias)

| Entrega | Descrição |
|---|---|
| Auditoria de CNIS **sintético** | Lê um extrato CNIS sintético, aponta lacunas, inconsistências e pendências para revisão |
| Consulta jurídica fundamentada | Responde perguntas citando dispositivo, URL oficial e versão do texto; **abstém-se** quando não há evidência suficiente |
| Relatório revisável | Relatório com achados, fundamentos e campos para o revisor aceitar, corrigir ou rejeitar |

**Fora do escopo do MVP:** nuvem pública (AWS etc.), acesso automático ao Meu INSS, decisão jurídica autônoma, jurisprudência sem fonte oficial verificável, Spark e Kafka.

Detalhes em [docs/escopo-mvp.md](docs/escopo-mvp.md).

## Arquitetura (on-premises)

```mermaid
flowchart LR
    A[PDFs e fontes oficiais] --> B[Python + Docling]
    B --> C[(MinIO<br/>Bronze)]
    C --> D[(DuckDB/Parquet<br/>Silver)]
    D --> E[dbt-duckdb<br/>Gold]
    E --> F[(PostgreSQL<br/>+ pgvector)]
    F --> G[FastAPI]
    G --> H[LangChain / LangGraph]
    H --> I[Streamlit]
    O[Dagster] -.orquestra.-> B & D & E
    M[OpenTelemetry + Langfuse local] -.monitora.-> G & H
```

- Execução local com Docker Compose; embeddings locais **BGE-M3**.
- Em produção, LLM **somente local** (Ollama). APIs externas apenas em desenvolvimento, com dados sintéticos e legislação pública.

Detalhes em [docs/arquitetura.md](docs/arquitetura.md) e nas [decisões de arquitetura (ADRs)](docs/adr/).

## Princípios inegociáveis

1. **Corpus 100% oficial.** Nenhuma lei, jurisprudência ou estatística sintética. Cada fonte registra URL, órgão, data de coleta, versão, vigência, SHA-256, status HTTP e licença ([registro](config/fontes.yaml)).
2. **Abstenção.** Sem evidência suficiente, o sistema diz que não sabe.
3. **Humano no comando.** Nenhuma conclusão jurídica sai sem revisão.
4. **Dados sintéticos rotulados.** Usados só em testes; CNIS real somente com autorização expressa e nunca neste repositório.
5. **Sem contornar bloqueios.** Nada de CAPTCHA, login privado ou scraping proibido. Fonte fora do ar: último snapshot verificado, com aviso de desatualização.

## Estado atual

Fase **0 — fundação**: documentação, políticas e verificações de segurança automatizadas. O código da aplicação começa na Sprint 1. Veja o [roadmap](docs/roadmap.md).

## Primeiros passos (contribuidores)

Requisitos: Python 3.11+ e Git.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pre-commit install
```

Verificações (as mesmas do CI):

```bash
pre-commit run --all-files
python -m pytest
python tools/check_pii.py --all
python tools/validar_fontes.py
```

Leia o [guia de contribuição](CONTRIBUTING.md) antes do primeiro PR.

## Documentação

| Documento | Conteúdo |
|---|---|
| [Escopo do MVP](docs/escopo-mvp.md) | Missão, entregas, fora de escopo, premissas em aberto |
| [Arquitetura](docs/arquitetura.md) | Componentes, camadas de dados, zonas de segurança |
| [Roadmap](docs/roadmap.md) | Sprints de 7 dias e entrega nos dias 43–45 |
| [Fontes de dados](docs/fontes-de-dados.md) | Política de fontes oficiais e proveniência |
| [Governança de dados](docs/governanca-de-dados.md) | LGPD, dados sintéticos, CNIS real |
| [Uso de IA](docs/uso-de-ia.md) | Modelos de desenvolvimento e regras para IA auxiliar |
| [Modelo de ameaças](docs/seguranca/modelo-de-ameacas.md) | Riscos e controles |
| [Configuração do GitHub](docs/seguranca/configuracao-github.md) | Checklist de segurança do repositório |
| [Aviso legal](docs/aviso-legal.md) | Limites de uso |

## Segurança

Veja [SECURITY.md](SECURITY.md). Resumo dos controles automatizados:

- **gitleaks** no pre-commit e varrendo todo o histórico no CI.
- **check_pii**: bloqueia CPF/NIT com dígito verificador válido e documentos (PDF, planilhas) fora das fixtures sintéticas.
- **CodeQL**, **Dependency Review** e **Dependabot**.
- GitHub Actions fixadas por SHA, token com permissão mínima e nenhum segredo no CI.

## Licença

**Em definição.** Até que um arquivo `LICENSE` seja publicado, nenhuma licença de uso é concedida: o código está visível, mas todos os direitos são reservados aos autores. Os textos legais coletados de fontes oficiais seguem os termos das respectivas fontes.
