# Governança de dados

> Este documento descreve controles técnicos. Não substitui parecer jurídico sobre LGPD (Lei 13.709/2018), que deve ser obtido antes de qualquer uso com dados reais.

## Classificação

| Classe | Exemplos | Onde pode existir |
|---|---|---|
| **Pública** | Legislação oficial, agregados de dados abertos | Repositório (só metadados e registros), MinIO, Postgres |
| **Sintética** | CNIS gerado para teste, perguntas de avaliação | Repositório (`tests/fixtures/sintetico/`), MinIO, Postgres |
| **Restrita** | CNIS real, relatório de pessoa real, nome, CPF, NIT | **Somente** na instalação local autorizada; nunca no repositório, CI, issues, LLM externo ou trace sem máscara |

O CNIS pode revelar **dado pessoal sensível** (por exemplo, benefício por incapacidade indica condição de saúde). Por padrão, todo CNIS real é tratado como sensível.

## Dados sintéticos

- Gerados por código do próprio projeto, com semente fixa para reprodutibilidade.
- **Rotulados** em três lugares: campo `origem = "SINTETICO"` em cada registro, marcador `DADOS SINTETICOS` no arquivo e marca d'água no relatório.
- Usam identificadores `SINT-000001`, **nunca** CPF ou NIT com dígito verificador válido, que poderia pertencer a uma pessoa real.
- Nomes de pessoas: usar padrões claramente fictícios (ex.: `Segurado Sintético 001`), não nomes plausíveis.
- Não podem ser derivados de CNIS real (nem "anonimizado" manualmente).
- Uso restrito a testes, avaliação e demonstração.

## CNIS real

Só entra no sistema quando **todas** as condições forem atendidas:

1. Autorização expressa do titular ou base legal definida pelo jurídico.
2. Instalação local com os controles de [segurança](seguranca/modelo-de-ameacas.md) ativos.
3. `PERMITIR_LLM_EXTERNO=false` e LLM local (Ollama).
4. Bucket `cnis-restrito` e schema de banco separados, com acesso restrito.
5. Prazo de retenção definido; descarte ao fim do prazo, com registro.

Proibido em qualquer caso: enviar CNIS real a provedores de LLM externos, a ferramentas de IA auxiliar, a issues/PRs, a logs de CI ou a traces sem máscara.

## Minimização

- Coletar só o necessário para a auditoria pedida.
- Mascarar CPF/NIT/nome em logs e traces (`MASCARAR_PII_EM_TRACES=true`).
- Relatórios exportados registram quem gerou e quando.

## Controles automatizados no repositório

- [`tools/check_pii.py`](../tools/check_pii.py): bloqueia CPF/NIT válidos e documentos (PDF, planilhas, compactados) fora das fixtures sintéticas; exige o marcador em fixtures; mascara números na saída.
- `.gitignore` bloqueia pastas de dados, documentos, bancos locais e volumes.
- gitleaks bloqueia segredos.

## Incidentes

Se um dado pessoal real for exposto (no repositório, em log de CI, em LLM externo):

1. **Conter**: tornar o conteúdo inacessível (editar/ocultar issue, remover artefato de CI, revogar credenciais envolvidas).
2. **Reportar** pelo canal privado do [SECURITY.md](../SECURITY.md), sem copiar o dado.
3. **Avaliar** com o controlador e o jurídico a necessidade de comunicar a ANPD e os titulares, nos termos do art. 48 da LGPD e da regulamentação da ANPD sobre incidentes (confirmar prazos vigentes com o jurídico).
4. **Limpar o histórico** do git apenas depois da contenção, lembrando que forks e clones podem manter cópias.
5. **Registrar** o incidente e a correção do processo que o permitiu.
