# Uso de IA

Dois usos distintos: (1) os **modelos que o sistema usa** e (2) a **IA auxiliar** que apoia quem desenvolve.

## 1. Modelos do sistema

### Produção

**Somente local**, via [Ollama](https://ollama.com/) (ex.: Qwen3 4B ou 8B, conforme o hardware). Sem tarifa por chamada e sem dado saindo da máquina. `PERMITIR_LLM_EXTERNO=false`.

### Desenvolvimento

Provedores externos podem ser usados por conveniência, **apenas com dados sintéticos rotulados e legislação pública**:

| Provedor | Uso | Observação |
|---|---|---|
| [Google AI Studio](https://aistudio.google.com/) | Gemini Flash | Verificar tier gratuito e termos de uso de dados |
| [Groq](https://console.groq.com/) | Modelos Llama/Qwen do catálogo | Verificar limites gratuitos |
| [OpenRouter](https://openrouter.ai/models) | Modelos marcados `:free` | Disponibilidade variável |
| [Ollama](https://ollama.com/) | Qwen3 4B/8B local | Depende do hardware |

Gratuidade, cotas e catálogo **não foram verificados em tempo real** e mudam com frequência. Antes de escolher um provedor:

1. testar a cota com um script e registrar o resultado na issue da tarefa;
2. ler os termos sobre retenção e uso dos dados enviados para treino (tiers gratuitos costumam permitir uso para melhoria do serviço);
3. manter o código independente de provedor (interface única de cliente LLM).

### Guarda no código

O cliente LLM deve:

- recusar chamada externa se `PERMITIR_LLM_EXTERNO` for `false`;
- recusar chamada externa para qualquer dado da zona **restrita**, independentemente da variável;
- registrar provedor, modelo e zona de dados em cada trace.

### Avaliação

- Conjunto de avaliação versionado (sintético + perguntas sobre legislação), com perguntas sem resposta para medir abstenção.
- Métricas mínimas: citação inventada (meta: zero), precisão da citação, taxa de abstenção correta.
- Comparar modelos com o mesmo conjunto antes de trocar o padrão.

## 2. IA auxiliar no desenvolvimento

Pode:

- explicar conceitos;
- sugerir código e testes;
- revisar trechos como segunda opinião.

**Nunca** pode:

- receber documentos reais, CNIS, dados pessoais ou trechos de dados de clientes;
- receber segredos, tokens, `.env` ou configurações internas;
- aprovar o próprio código: a revisão de PR é sempre humana e cruzada;
- ser a fonte de uma regra previdenciária. Toda regra precisa de dispositivo legal oficial citado.

Quem usa IA auxiliar declara no PR onde ela ajudou e responde integralmente pelo código.
