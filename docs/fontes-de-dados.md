# Fontes de dados

## Política

1. **Corpus jurídico 100% oficial.** Nenhuma lei, jurisprudência ou estatística sintética.
2. **Acesso permitido apenas por download público estável ou API documentada.** Nada de CAPTCHA, login privado ou scraping proibido pelos termos ou pelo robots.txt. Bloqueios não são contornados.
3. **Fonte só entra após teste de acesso com Python** e registro completo de proveniência em [`config/fontes.yaml`](../config/fontes.yaml).
4. **Indisponibilidade**: usar o último snapshot verificado, com **aviso de desatualização** visível na resposta e no relatório.
5. **Evidência insuficiente**: o sistema se abstém.
6. Nenhum portal externo tem garantia de disponibilidade permanente; o sistema precisa funcionar a partir dos snapshots.

## Proveniência obrigatória

Para cada coleta, registrar:

| Campo | Exemplo |
|---|---|
| URL | `https://www.planalto.gov.br/...` |
| Órgão | Presidência da República |
| Data de coleta | `2027-01-05` |
| Versão | texto compilado / edição |
| Vigência | intervalo de vigência do texto coletado |
| SHA-256 | hash do conteúdo bruto salvo no MinIO |
| Status HTTP | `200` |
| Licença / termos | link e resumo dos termos de uso |

O validador [`tools/validar_fontes.py`](../tools/validar_fontes.py) roda no pre-commit e no CI e impede marcar uma fonte como `aprovada` sem esses campos, com URL fora de domínio oficial (`.gov.br`, `.jus.br`, `.leg.br`, `.mp.br`) ou sem HTTPS.

## Coleta

- Retry com backoff exponencial e limite de tentativas; respeitar `Retry-After`.
- Requisições identificadas com User-Agent genérico do projeto, sem dados pessoais de quem opera.
- Taxa de requisição baixa; downloads fora do horário de pico quando possível.
- Atualização incremental: comparar hash (e ETag/Last-Modified, quando a fonte oferecer); nova versão gera novo objeto no MinIO, sem sobrescrever o anterior.

## Fontes previstas

| Fonte | Uso no MVP | Status |
|---|---|---|
| [EC 103/2019 — Planalto](https://www.planalto.gov.br/ccivil_03/constituicao/emendas/emc/emc103.htm) | Fonte primária | pendente de teste de acesso |
| Lei 8.213/1991 — Planalto | Benefícios | pendente; validar URL e versão |
| Lei 8.212/1991 — Planalto | Custeio | pendente; validar URL e versão |
| Decreto 3.048/1999 — Planalto | Regulamento | pendente; validar URL e versão |
| [Dados Abertos INSS](https://dadosabertos.inss.gov.br/dataset/) | Benefícios concedidos, emitidos e mantidos: amostra **agregada**, sem dados pessoais; nunca como histórico individual | pendente |
| [DataJud — CNJ](https://www.cnj.jus.br/sistemas/datajud/api-publica/) | Opcional: só metadados processuais, sem inteiro teor | pendente; verificar termos e uso comercial |
| Jurisprudência | Só inteiro teor ou ementa oficial verificável | **excluída do MVP** até haver fonte acessível e permitida |

Observação: textos de leis e decretos não são protegidos por direito autoral (Lei 9.610/1998, art. 8º, IV), mas os termos de uso de cada portal e as licenças dos datasets abertos ainda precisam ser registrados e confirmados pelo jurídico.

## Como propor uma fonte nova

Abra uma issue com o modelo **"Nova fonte oficial"**, informando URL, órgão, termos e resultado do teste de acesso.
