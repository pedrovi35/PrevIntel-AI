# Registros de decisão de arquitetura (ADR)

Cada decisão relevante vira um arquivo numerado. Decisões não são apagadas: uma nova ADR pode substituir outra (status "Substituída por ADR-XXXX").

| ADR | Título | Status |
|---|---|---|
| [0001](0001-arquitetura-on-premises.md) | Arquitetura on-premises em camadas, sem nuvem pública, Spark ou Kafka | Aceita |
| [0002](0002-corpus-oficial-e-abstencao.md) | Corpus exclusivamente oficial e política de abstenção | Aceita |
| [0003](0003-modelos-llm.md) | LLM local em produção; provedores externos só em desenvolvimento | Aceita |
| [0004](0004-repositorio-publico.md) | Desenvolvimento em repositório público | Aceita |

## Modelo

```markdown
# ADR-XXXX: Título

- Status: Proposta | Aceita | Substituída por ADR-YYYY
- Data: AAAA-MM-DD

## Contexto
## Decisão
## Alternativas consideradas
## Consequências
```
