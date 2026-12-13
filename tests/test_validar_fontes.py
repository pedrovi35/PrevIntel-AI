"""Testes do validador do registro de fontes oficiais."""

from __future__ import annotations

import copy
from pathlib import Path

import pytest
import yaml

from tools import validar_fontes

FONTE_PENDENTE = {
    "id": "planalto-exemplo",
    "titulo": "Lei de exemplo",
    "orgao": "Planalto",
    "tipo": "legislacao",
    "url": "https://www.planalto.gov.br/ccivil_03/leis/exemplo.htm",
    "status": "pendente",
    "obrigatoria": True,
    "licenca_termos": None,
    "coleta": None,
}

COLETA_OK = {
    "data": "2027-01-05",
    "versao": "texto compilado",
    "vigencia": "vigente na data da coleta",
    "sha256": "a" * 64,
    "http_status": 200,
    "metodo": "GET direto",
}


def registro(*fontes: dict) -> dict:
    return {"versao_schema": 1, "fontes": list(fontes)}


def test_registro_do_repositorio_e_valido() -> None:
    dados = yaml.safe_load(Path("config/fontes.yaml").read_text(encoding="utf-8"))
    assert validar_fontes.validar_registro(dados) == []


def test_fonte_pendente_valida() -> None:
    assert validar_fontes.validar_registro(registro(FONTE_PENDENTE)) == []


def test_aprovada_sem_proveniencia_e_rejeitada() -> None:
    fonte = {**FONTE_PENDENTE, "status": "aprovada"}
    erros = validar_fontes.validar_registro(registro(fonte))
    assert any("licenca_termos" in e for e in erros)
    assert any("coleta" in e for e in erros)


def test_aprovada_completa_passa() -> None:
    fonte = {
        **FONTE_PENDENTE,
        "status": "aprovada",
        "licenca_termos": "Ato oficial; termos do portal registrados em docs.",
        "coleta": COLETA_OK,
    }
    assert validar_fontes.validar_registro(registro(fonte)) == []


@pytest.mark.parametrize(
    ("campo", "valor", "trecho"),
    [
        ("sha256", "xyz", "sha256"),
        ("http_status", 403, "http_status"),
        ("data", "05/01/2027", "AAAA-MM-DD"),
        ("versao", "", "versao"),
    ],
)
def test_coleta_invalida(campo: str, valor: object, trecho: str) -> None:
    coleta = {**COLETA_OK, campo: valor}
    fonte = {**FONTE_PENDENTE, "status": "aprovada", "licenca_termos": "x", "coleta": coleta}
    erros = validar_fontes.validar_registro(registro(fonte))
    assert any(trecho in e for e in erros)


@pytest.mark.parametrize(
    "url",
    [
        "http://www.planalto.gov.br/lei.htm",
        "https://blog-juridico.com.br/lei.htm",
        "https://planalto.gov.br.exemplo.com/lei.htm",
    ],
)
def test_url_nao_oficial_ou_sem_https(url: str) -> None:
    erros = validar_fontes.validar_registro(registro({**FONTE_PENDENTE, "url": url}))
    assert erros


def test_id_duplicado() -> None:
    outra = copy.deepcopy(FONTE_PENDENTE)
    erros = validar_fontes.validar_registro(registro(FONTE_PENDENTE, outra))
    assert any("duplicado" in e for e in erros)


def test_enum_invalido() -> None:
    fonte = {**FONTE_PENDENTE, "tipo": "blog", "status": "ok"}
    erros = validar_fontes.validar_registro(registro(fonte))
    assert any("tipo" in e for e in erros) and any("status" in e for e in erros)


def test_estrutura_invalida() -> None:
    assert validar_fontes.validar_registro({"outra": []})
