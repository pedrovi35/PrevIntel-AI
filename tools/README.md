# tools/

Verificações de segurança e governança usadas no pre-commit e no CI.

| Script | O que faz | Como rodar |
|---|---|---|
| `check_pii.py` | Bloqueia CPF/NIT com dígito verificador válido e documentos (PDF, planilhas, compactados) fora de `tests/fixtures/sintetico/`. Exige o marcador `DADOS SINTETICOS` nas fixtures. Mascara os números na saída. | `python tools/check_pii.py --all` |
| `validar_fontes.py` | Valida `config/fontes.yaml`: domínio oficial, HTTPS, enums, ids únicos e proveniência completa para fontes aprovadas. | `python tools/validar_fontes.py` |

Testes: `python -m pytest tests/`.

Limitações de `check_pii.py`:

- Detecta CPF e NIT/PIS/PASEP; não detecta nomes, endereços ou RG.
- Um número de 11 dígitos qualquer tem cerca de 2% de chance de passar no dígito verificador; nesses falsos positivos, use `pii:ignore` na linha e justifique no PR.
- Não inspeciona o conteúdo de imagens nem de binários (que são bloqueados por extensão).
