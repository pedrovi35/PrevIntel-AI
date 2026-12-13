"""Bloqueia dados pessoais (CPF, NIT/PIS/PASEP) e documentos binários no repositório.

O repositório é público. Nenhum dado pessoal real pode ser versionado, nem mesmo em
testes. Este verificador roda no pre-commit e no CI.

Regras:
  1. CPF ou NIT com dígitos verificadores válidos => bloqueado (pode pertencer a uma
     pessoa real). Números com DV inválido não são reportados.
  2. Documentos (.pdf, .docx, .xlsx, .zip ...) => bloqueados fora de
     ``tests/fixtures/sintetico/``.
  3. Arquivos em ``tests/fixtures/sintetico/`` só são aceitos se contiverem o marcador
     ``DADOS SINTETICOS`` (arquivos de texto) ou tiverem o prefixo ``sintetico_`` no
     nome (binários).
  4. Uma linha com o comentário ``pii:ignore`` é ignorada. Use apenas para falsos
     positivos evidentes; o revisor do PR deve confirmar.

A saída nunca imprime o número completo: os logs de CI de um repositório público
também são públicos.

Uso:
    python tools/check_pii.py ARQUIVO [ARQUIVO ...]
    python tools/check_pii.py --all        # todos os arquivos versionados
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

PASTA_SINTETICA = "tests/fixtures/sintetico/"
MARCADOR_SINTETICO = "DADOS SINTETICOS"
COMENTARIO_IGNORAR = "pii:ignore"
TAMANHO_MAXIMO_BYTES = 5 * 1024 * 1024

EXTENSOES_BLOQUEADAS = frozenset(
    {
        ".pdf",
        ".doc",
        ".docx",
        ".odt",
        ".rtf",
        ".xls",
        ".xlsx",
        ".ods",
        ".zip",
        ".7z",
        ".rar",
        ".tar",
        ".gz",
        ".parquet",
        ".duckdb",
        ".db",
        ".sqlite",
        ".dump",
        ".bak",
    }
)

# Formatos aceitos: NNN.NNN.NNN-DD | NNNNNNNNN-DD | 11 dígitos isolados
RE_CPF_FORMATADO = re.compile(r"(?<![\d.])(\d{3})\.?(\d{3})\.?(\d{3})-(\d{2})(?![\d-])")
# NIT/PIS/PASEP: NNN.NNNNN.NN-D
RE_NIT_FORMATADO = re.compile(r"(?<![\d.])(\d{3})\.(\d{5})\.(\d{2})-(\d)(?![\d-])")
RE_ONZE_DIGITOS = re.compile(r"(?<![\w.\-])(\d{11})(?![\w\-])")

PESOS_NIT = (3, 2, 9, 8, 7, 6, 5, 4, 3, 2)


@dataclass(frozen=True)
class Achado:
    caminho: str
    linha: int
    tipo: str
    valor_mascarado: str

    def __str__(self) -> str:
        return f"{self.caminho}:{self.linha}: {self.tipo} {self.valor_mascarado}"


def cpf_valido(digitos: str) -> bool:
    """Valida os dois dígitos verificadores de um CPF (11 dígitos, sem máscara)."""
    if len(digitos) != 11 or not digitos.isdigit() or len(set(digitos)) == 1:
        return False
    numeros = [int(d) for d in digitos]
    for posicao in (9, 10):
        pesos = range(posicao + 1, 1, -1)
        soma = sum(n * peso for n, peso in zip(numeros[:posicao], pesos, strict=True))
        dv = (soma * 10) % 11 % 10
        if dv != numeros[posicao]:
            return False
    return True


def nit_valido(digitos: str) -> bool:
    """Valida o dígito verificador de NIT/PIS/PASEP (11 dígitos, sem máscara)."""
    if len(digitos) != 11 or not digitos.isdigit() or len(set(digitos)) == 1:
        return False
    soma = sum(int(d) * p for d, p in zip(digitos[:10], PESOS_NIT, strict=True))
    resto = soma % 11
    dv = 0 if resto < 2 else 11 - resto
    return dv == int(digitos[10])


def mascarar(digitos: str) -> str:
    """Mantém apenas os dois últimos dígitos, para o revisor localizar sem expor."""
    return "*" * (len(digitos) - 2) + digitos[-2:]


def procurar_na_linha(linha: str) -> list[tuple[str, str]]:
    """Retorna (tipo, dígitos) de cada identificador válido encontrado na linha."""
    if COMENTARIO_IGNORAR in linha:
        return []
    achados: list[tuple[str, str]] = []
    vistos: set[str] = set()

    for m in RE_NIT_FORMATADO.finditer(linha):
        digitos = "".join(m.groups())
        if nit_valido(digitos) and digitos not in vistos:
            vistos.add(digitos)
            achados.append(("NIT/PIS", digitos))

    for m in RE_CPF_FORMATADO.finditer(linha):
        digitos = "".join(m.groups())
        if cpf_valido(digitos) and digitos not in vistos:
            vistos.add(digitos)
            achados.append(("CPF", digitos))

    for m in RE_ONZE_DIGITOS.finditer(linha):
        digitos = m.group(1)
        if digitos in vistos:
            continue
        if cpf_valido(digitos):
            vistos.add(digitos)
            achados.append(("CPF", digitos))
        elif nit_valido(digitos):
            vistos.add(digitos)
            achados.append(("NIT/PIS", digitos))
    return achados


def _normalizar(caminho: Path) -> str:
    return caminho.as_posix().removeprefix("./")


def verificar_arquivo(caminho: Path) -> list[Achado]:
    nome = _normalizar(caminho)
    em_pasta_sintetica = nome.startswith(PASTA_SINTETICA)

    if caminho.suffix.lower() in EXTENSOES_BLOQUEADAS:
        if not em_pasta_sintetica:
            return [Achado(nome, 0, "DOCUMENTO", f"extensão {caminho.suffix} fora de fixtures")]
        if not caminho.name.startswith("sintetico_"):
            return [Achado(nome, 0, "DOCUMENTO", "binário sintético sem prefixo 'sintetico_'")]
        return []

    try:
        if caminho.stat().st_size > TAMANHO_MAXIMO_BYTES:
            return [Achado(nome, 0, "TAMANHO", "arquivo acima de 5 MB")]
        conteudo = caminho.read_bytes()
    except OSError as erro:
        return [Achado(nome, 0, "LEITURA", type(erro).__name__)]

    if b"\x00" in conteudo[:8192]:
        return []  # binário não listado (ex.: imagem); fora do escopo desta verificação

    texto = conteudo.decode("utf-8", errors="ignore")

    if em_pasta_sintetica and MARCADOR_SINTETICO not in texto:
        return [Achado(nome, 0, "ROTULO", f"fixture sem o marcador '{MARCADOR_SINTETICO}'")]

    achados: list[Achado] = []
    for numero, linha in enumerate(texto.splitlines(), start=1):
        for tipo, digitos in procurar_na_linha(linha):
            if em_pasta_sintetica:
                tipo = f"{tipo} (use identificador SINT-*, nunca CPF/NIT válido)"
            achados.append(Achado(nome, numero, tipo, mascarar(digitos)))
    return achados


def arquivos_versionados() -> list[Path]:
    saida = subprocess.run(  # noqa: S603 - comando fixo, sem entrada do usuário
        ["git", "ls-files", "-z"],  # noqa: S607 - git resolvido pelo PATH de propósito
        check=True,
        capture_output=True,
    ).stdout
    return [Path(p) for p in saida.decode().split("\0") if p]


def verificar(caminhos: Iterable[Path]) -> list[Achado]:
    achados: list[Achado] = []
    for caminho in caminhos:
        if caminho.is_file():
            achados.extend(verificar_arquivo(caminho))
    return achados


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("arquivos", nargs="*", type=Path)
    parser.add_argument("--all", action="store_true", help="verifica todos os arquivos do git")
    args = parser.parse_args(argv)

    caminhos = arquivos_versionados() if args.all else args.arquivos
    achados = verificar(caminhos)
    if not achados:
        return 0

    print("Possíveis dados pessoais ou documentos bloqueados:", file=sys.stderr)
    for achado in achados:
        print(f"  {achado}", file=sys.stderr)
    print(
        "\nO repositório é público. Remova o dado, use identificadores SINT-* em dados "
        "sintéticos ou, se for falso positivo, adicione 'pii:ignore' na linha e justifique "
        "no PR. Veja docs/governanca-de-dados.md.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
