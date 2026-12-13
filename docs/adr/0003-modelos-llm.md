# ADR-0003: LLM local em produção; provedores externos só em desenvolvimento

- Status: Aceita
- Data: 2026-12-13

## Contexto

Tiers gratuitos de provedores externos (Google AI Studio, Groq, OpenRouter) aceleram o desenvolvimento, mas têm cotas instáveis e termos que podem permitir retenção dos dados enviados. Dados previdenciários reais não podem sair da instalação.

## Decisão

- Produção: somente Ollama local (Qwen3 4B/8B conforme hardware).
- Desenvolvimento: provedores externos permitidos apenas com dados sintéticos rotulados e legislação pública, controlados por `PERMITIR_LLM_EXTERNO`.
- O cliente LLM bloqueia dados da zona restrita para provedores externos, independentemente da configuração.
- Código independente de provedor; a escolha do modelo padrão é feita por avaliação no conjunto versionado.

## Alternativas consideradas

- **Só API externa**: melhor qualidade por custo zero inicial, mas inviável com dados reais e sujeita a mudanças de cota.
- **Só local desde o início**: mais seguro, mas lento em máquinas de desenvolvimento modestas.

## Consequências

- Qualidade em produção limitada por modelos pequenos; compensada por recuperação, verificação de citação e abstenção.
- Necessidade de testar cotas antes de adotar qualquer provedor externo.
