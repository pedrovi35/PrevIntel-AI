# Arquitetura

Tudo roda **on-premises** com Docker Compose. Nenhum serviço de nuvem pública no MVP.

## Fluxo de dados

```mermaid
flowchart LR
    subgraph Fontes
        P[Planalto<br/>legislação]
        I[Dados Abertos INSS]
        J[DataJud CNJ<br/>opcional]
        C[CNIS sintético]
    end
    subgraph Ingestao[Ingestão - Python]
        D[Docling<br/>PDF/HTML -> estrutura]
        R[Coletor HTTP<br/>retry + backoff + hash]
    end
    subgraph Lake[Camadas de dados]
        B[(MinIO Bronze<br/>bruto, imutável, versionado)]
        S[(DuckDB/Parquet Silver<br/>limpo e normalizado)]
        G[dbt-duckdb Gold<br/>modelos de negócio]
    end
    subgraph Servico[Serviço]
        PG[(PostgreSQL + pgvector)]
        API[FastAPI]
        AG[LangGraph<br/>agentes]
        UI[Streamlit]
    end
    P & I & J --> R
    C --> D
    R --> B
    D --> B
    B --> S --> G --> PG
    PG --> API --> AG
    API --> UI
    AG --> LLM[Ollama local<br/>Qwen3]
    DG[Dagster] -.orquestra.-> R & D & S & G
    OBS[OpenTelemetry + Langfuse local] -.observa.-> API & AG
```

## Componentes

| Componente | Papel | Observações de segurança |
|---|---|---|
| **Coletor HTTP** (Python) | Baixa fontes oficiais com retry e backoff exponencial, atualização incremental (ETag/Last-Modified quando disponível) | Respeita robots.txt e termos; nunca contorna bloqueio; registra status HTTP e SHA-256 |
| **Docling** | Converte PDF/HTML em estrutura (seções, artigos, tabelas) | Roda em container com limite de CPU/memória; PDFs não confiáveis |
| **MinIO (Bronze)** | Armazena o bruto, imutável, com versionamento de objetos | Buckets separados: `corpus-oficial` e `cnis-restrito`; sem acesso anônimo |
| **DuckDB/Parquet (Silver)** | Limpeza, normalização, deduplicação | Sem dados pessoais nas tabelas de corpus |
| **dbt-duckdb (Gold)** | Modelos de negócio: artigos com vigência, vínculos CNIS, métricas agregadas INSS | Testes dbt para unicidade, nulidade e vigência |
| **PostgreSQL + pgvector** | Chunks, embeddings, metadados de proveniência, relatórios e revisões | Usuários com privilégio mínimo; schema separado para dados pessoais |
| **BGE-M3** | Embeddings locais multilíngues | Pesos baixados de fonte confiável, com hash registrado |
| **FastAPI** | API interna | Autenticação obrigatória; validação de entrada com Pydantic; limites de tamanho de upload |
| **LangGraph** | Orquestração do agente: recuperar → responder → verificar citação → abster-se | Ferramentas com lista fechada; sem acesso à internet em produção |
| **Streamlit** | Interface de consulta e revisão | Sem autenticação nativa: exposto só em `127.0.0.1` ou atrás de proxy autenticado |
| **Dagster** | Orquestra ingestão e transformações | UI apenas local |
| **OpenTelemetry + Langfuse** | Traces, métricas e avaliação de LLM | Locais; PII mascarada antes do envio (`MASCARAR_PII_EM_TRACES`) |

## Zonas de dados

| Zona | Conteúdo | Regras |
|---|---|---|
| **Pública** | Legislação oficial, agregados de dados abertos | Pode ir para LLM externo em desenvolvimento |
| **Sintética** | CNIS e casos de teste gerados, rotulados | Pode ir para LLM externo em desenvolvimento; nunca misturar com dados reais |
| **Restrita** | CNIS real e relatórios de pessoas reais | **Só processamento local.** Nunca no repositório, em LLM externo, em CI ou em traces sem máscara |

O cliente de LLM verifica `PERMITIR_LLM_EXTERNO` e a zona do dado antes de qualquer chamada: dado da zona restrita nunca sai para provedor externo, mesmo que a variável esteja ligada.

## Fluxo da consulta jurídica

1. Recuperação híbrida no corpus (pgvector + busca textual), filtrando por vigência.
2. Geração da resposta pelo LLM, restrita aos trechos recuperados.
3. **Verificação de citação**: cada citação precisa corresponder a um chunk existente (id, URL, hash). Falhou → descarta a resposta.
4. **Abstenção** se não houver trecho que sustente a resposta ou se a confiança ficar abaixo do limiar.
5. Aviso de desatualização se algum trecho vier de snapshot antigo.

## Decisões

Registradas em [docs/adr/](adr/).
