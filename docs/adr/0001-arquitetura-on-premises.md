# ADR-0001: Arquitetura on-premises em camadas, sem nuvem pública, Spark ou Kafka

- Status: Aceita
- Data: 2026-12-13

## Contexto

O MVP precisa ficar pronto em 45 dias, processar dados previdenciários (potencialmente sensíveis) e rodar sem custo recorrente de nuvem. O volume do corpus (algumas leis e decretos, amostras agregadas de dados abertos) é pequeno.

## Decisão

Pipeline local em camadas: Python/Docling → MinIO (Bronze) → DuckDB/Parquet (Silver) → dbt-duckdb (Gold) → PostgreSQL/pgvector → FastAPI → LangChain/LangGraph → Streamlit. Dagster orquestra, Docker Compose executa, OpenTelemetry e Langfuse locais observam. Embeddings locais BGE-M3.

## Alternativas consideradas

- **AWS/nuvem gerenciada**: mais rápido para escalar, mas adiciona custo, dependência externa e transferência de dados pessoais para terceiros.
- **Spark/Kafka**: projetados para volumes e fluxos que o MVP não tem; aumentariam a complexidade operacional sem ganho.
- **Banco vetorial dedicado**: pgvector atende o volume e evita mais um serviço.

## Consequências

- Dados ficam sob controle de quem opera a instalação.
- Escala limitada a uma máquina; aceitável para o MVP.
- Desempenho do LLM depende do hardware local.
- Revisitar se houver mais de um cliente simultâneo ou volume ordens de grandeza maior.
