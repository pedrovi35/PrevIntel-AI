# ADR-0002: Corpus exclusivamente oficial e política de abstenção

- Status: Aceita
- Data: 2026-12-13

## Contexto

Respostas jurídicas erradas ou com fundamento inventado causam dano direto ao segurado e responsabilidade a quem usa o sistema. Modelos de linguagem podem inventar artigos e ementas.

## Decisão

- O corpus aceita apenas fontes oficiais (domínios `.gov.br`, `.jus.br`, `.leg.br`, `.mp.br`), acessadas por download público ou API documentada, com proveniência completa (URL, órgão, data, versão, vigência, SHA-256, status HTTP, licença).
- Nenhuma lei, jurisprudência ou estatística sintética.
- Jurisprudência fica fora do MVP até existir fonte oficial verificável e permitida.
- Toda citação gerada é verificada contra o corpus; sem evidência suficiente, o sistema se abstém.
- Fonte indisponível: último snapshot verificado com aviso de desatualização.

## Alternativas consideradas

- **Sites jurídicos não oficiais e agregadores**: mais fáceis de coletar, mas sem garantia de fidelidade nem permissão de uso.
- **Responder sempre, com aviso genérico**: aumenta a cobertura aparente, mas transfere o risco para o usuário.

## Consequências

- Cobertura menor, sobretudo sem jurisprudência.
- Respostas auditáveis: cada afirmação aponta para um texto oficial identificado por hash.
- Validação automática em `tools/validar_fontes.py`.
