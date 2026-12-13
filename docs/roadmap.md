# Roadmap — 45 dias

Proposta inicial; revisada na demo de cada sprint. Seis sprints de 7 dias (dias 1–42) e entrega nos dias 43–45. Toda tarefa termina com evidência executável, teste e README curto.

| Sprint | Dias | Objetivo | Evidência na demo |
|---|---|---|---|
| **S0** | antes do dia 1 | Fundação do repositório: documentação, políticas, verificações de segurança | CI verde; `pre-commit run --all-files` |
| **S1** | 1–7 | Docker Compose (MinIO, PostgreSQL/pgvector, Dagster) com credenciais via `.env`; coletor HTTP com retry, backoff, hash e snapshot; teste de acesso às fontes do Planalto | `docker compose up`; EC 103/2019 no Bronze com SHA-256 e registro aprovado em `config/fontes.yaml` |
| **S2** | 8–14 | Ingestão das Leis 8.213 e 8.212 e do Decreto 3.048 com Docling; camada Silver (artigos, parágrafos, incisos, vigência); amostra agregada dos Dados Abertos INSS | Consulta DuckDB lista artigos com origem e hash; testes de parsing |
| **S3** | 15–21 | Modelos Gold com dbt-duckdb e testes; chunking jurídico; embeddings BGE-M3; carga no pgvector | Busca semântica retorna artigo correto para perguntas de teste |
| **S4** | 22–28 | Gerador de CNIS sintético rotulado; extração e regras de auditoria candidatas | Relatório de achados para 3 perfis sintéticos; regras marcadas para validação jurídica |
| **S5** | 29–35 | FastAPI + LangGraph: recuperação, resposta, verificação de citação e abstenção; guarda de LLM externo | Conjunto de avaliação: zero citação inventada; abstenção medida |
| **S6** | 36–42 | Streamlit (consulta e revisão do relatório); OpenTelemetry + Langfuse locais com PII mascarada | Revisor aceita/corrige/rejeita achados; traces sem PII |
| **Entrega** | 43–45 | Endurecimento de segurança, documentação final, demo, lista de pendências para validação jurídica | Demo ponta a ponta; checklist de segurança completo |

## Riscos de cronograma

| Risco | Mitigação |
|---|---|
| Portal oficial instável ou com bloqueio | Snapshot verificado com aviso de desatualização; nunca contornar |
| Docling com baixa qualidade em leis compiladas (textos revogados tachados) | Tratar HTML do Planalto como fonte preferencial; testes de parsing por artigo |
| Hardware insuficiente para Qwen3 8B | Qwen3 4B como padrão; medir latência na S5 |
| Cotas gratuitas de APIs externas mudam | Ollama como padrão; provedores externos apenas como conveniência em desenvolvimento |
| Validação jurídica atrasa | Regras seguem marcadas como "não validadas"; MVP demonstra só com dados sintéticos |
