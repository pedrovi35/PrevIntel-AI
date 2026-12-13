# Fixtures sintéticas

DADOS SINTETICOS — nenhum arquivo desta pasta representa pessoa real.

Regras (verificadas por `tools/check_pii.py`):

- Arquivos de texto contêm o marcador `DADOS SINTETICOS`.
- Binários (ex.: PDF de CNIS sintético) usam o prefixo `sintetico_` no nome.
- Identificadores no formato `SINT-000001`; nunca CPF ou NIT com dígito verificador válido.
- Nomes claramente fictícios (ex.: `Segurado Sintético 001`).
