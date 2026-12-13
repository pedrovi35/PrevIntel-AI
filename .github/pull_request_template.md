## O que muda

<!-- Uma tarefa por PR. Descreva em 2–3 linhas o que foi feito e por quê. -->

Tarefa/issue: #

## Evidência executável

<!-- Comando que o revisor roda para ver funcionando, e a saída esperada. -->

```bash

```

## Checklist

- [ ] PR pequeno, com uma única tarefa
- [ ] Teste automatizado novo ou atualizado (`python -m pytest` passa)
- [ ] README curto do módulo criado/atualizado
- [ ] `pre-commit run --all-files` passa localmente
- [ ] **Nenhum dado real**: sem CNIS, CPF, NIT, nome de pessoa, PDF ou planilha de cliente
- [ ] Dados de teste são sintéticos, rotulados (`DADOS SINTETICOS`) e usam identificadores `SINT-*`
- [ ] Nenhum segredo, token ou URL interna (usar `.env`, nunca o código)
- [ ] Se usa nova fonte: registrada em `config/fontes.yaml` com proveniência completa
- [ ] Se envolve LLM externo: só recebe dados sintéticos ou legislação pública
- [ ] Se altera regra previdenciária: marcado para validação jurídica

## Uso de IA auxiliar

<!-- Se uma IA sugeriu código ou testes, diga onde. A revisão é sempre humana. -->

- [ ] Não usei IA auxiliar
- [ ] Usei IA auxiliar em: ___ (revisei e entendo todo o código)
