"""Valida o registro de fontes oficiais (config/fontes.yaml).

Regra do projeto: o corpus jurídico é 100% oficial. Uma fonte só pode ser marcada
como ``aprovada`` depois de testada com Python e com toda a proveniência registrada:
URL, órgão, data de coleta, versão, vigência, hash SHA-256, status HTTP e
licença/termos.

Uso:
    python tools/validar_fontes.py [config/fontes.yaml]
"""

from __future__ import annotations

import re
import sys
from collections.abc import Sequence
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import yaml

CAMINHO_PADRAO = Path("config/fontes.yaml")

TIPOS = frozenset({"legislacao", "dados_abertos", "metadados_processuais", "jurisprudencia"})
STATUS = frozenset({"pendente", "aprovada", "rejeitada", "suspensa"})
DOMINIOS_OFICIAIS = (".gov.br", ".jus.br", ".leg.br", ".mp.br")
CAMPOS_OBRIGATORIOS = ("id", "titulo", "orgao", "tipo", "url", "status", "obrigatoria")
CAMPOS_COLETA = ("data", "versao", "vigencia", "sha256", "http_status", "metodo")
RE_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
RE_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def dominio_oficial(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return any(host.endswith(sufixo) for sufixo in DOMINIOS_OFICIAIS)


def _validar_coleta(prefixo: str, coleta: Any) -> list[str]:
    if not isinstance(coleta, dict):
        return [f"{prefixo}: fonte aprovada exige bloco 'coleta'"]
    erros = [f"{prefixo}: coleta.{c} ausente" for c in CAMPOS_COLETA if coleta.get(c) in (None, "")]
    sha = coleta.get("sha256")
    if sha and not RE_SHA256.match(str(sha)):
        erros.append(f"{prefixo}: coleta.sha256 deve ter 64 caracteres hexadecimais minúsculos")
    if coleta.get("http_status") not in (None, 200):
        erros.append(f"{prefixo}: coleta.http_status deve ser 200 para aprovação")
    data = coleta.get("data")
    if data and not isinstance(data, date):
        try:
            date.fromisoformat(str(data))
        except ValueError:
            erros.append(f"{prefixo}: coleta.data deve estar no formato AAAA-MM-DD")
    return erros


def validar_fonte(fonte: Any, indice: int) -> list[str]:
    if not isinstance(fonte, dict):
        return [f"fontes[{indice}]: deve ser um mapeamento"]
    prefixo = f"fontes[{indice}] ({fonte.get('id', '?')})"
    erros = [f"{prefixo}: campo '{c}' ausente" for c in CAMPOS_OBRIGATORIOS if c not in fonte]

    if "id" in fonte and not RE_ID.match(str(fonte["id"])):
        erros.append(f"{prefixo}: id deve ser kebab-case minúsculo")
    if "tipo" in fonte and fonte["tipo"] not in TIPOS:
        erros.append(f"{prefixo}: tipo inválido (use um de {sorted(TIPOS)})")
    if "status" in fonte and fonte["status"] not in STATUS:
        erros.append(f"{prefixo}: status inválido (use um de {sorted(STATUS)})")

    url = str(fonte.get("url", ""))
    if url and urlparse(url).scheme != "https":
        erros.append(f"{prefixo}: url deve usar https")
    if url and not dominio_oficial(url):
        erros.append(f"{prefixo}: url fora de domínio oficial {DOMINIOS_OFICIAIS}")

    if fonte.get("status") == "aprovada":
        if not fonte.get("licenca_termos"):
            erros.append(f"{prefixo}: fonte aprovada exige 'licenca_termos'")
        erros.extend(_validar_coleta(prefixo, fonte.get("coleta")))
    return erros


def validar_registro(dados: Any) -> list[str]:
    if not isinstance(dados, dict) or not isinstance(dados.get("fontes"), list):
        return ["o arquivo deve conter a chave 'fontes' com uma lista"]
    erros: list[str] = []
    ids: set[str] = set()
    for i, fonte in enumerate(dados["fontes"]):
        erros.extend(validar_fonte(fonte, i))
        if isinstance(fonte, dict) and "id" in fonte:
            if fonte["id"] in ids:
                erros.append(f"fontes[{i}]: id duplicado '{fonte['id']}'")
            ids.add(fonte["id"])
    return erros


def main(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    caminho = Path(args[0]) if args else CAMINHO_PADRAO
    dados = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    erros = validar_registro(dados)
    if erros:
        print(f"{caminho}: {len(erros)} problema(s)", file=sys.stderr)
        for erro in erros:
            print(f"  - {erro}", file=sys.stderr)
        return 1
    total = len(dados["fontes"])
    aprovadas = sum(1 for f in dados["fontes"] if f.get("status") == "aprovada")
    print(f"{caminho}: OK ({total} fontes, {aprovadas} aprovadas)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
