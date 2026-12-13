"""Testes do verificador de dados pessoais.

Nenhum CPF/NIT válido aparece literalmente neste arquivo: os números são gerados em
tempo de execução, para que o próprio teste não vire um vazamento.
"""

from __future__ import annotations

import random
from pathlib import Path

import pytest

from tools import check_pii


def gerar_cpf(semente: int) -> str:
    rng = random.Random(semente)
    base = [rng.randint(0, 9) for _ in range(9)]
    for posicao in (9, 10):
        soma = sum(n * p for n, p in zip(base, range(posicao + 1, 1, -1), strict=True))
        base.append((soma * 10) % 11 % 10)
    return "".join(map(str, base))


def gerar_nit(semente: int) -> str:
    rng = random.Random(semente)
    base = [rng.randint(0, 9) for _ in range(10)]
    resto = sum(n * p for n, p in zip(base, check_pii.PESOS_NIT, strict=True)) % 11
    base.append(0 if resto < 2 else 11 - resto)
    return "".join(map(str, base))


def formatar_cpf(d: str) -> str:
    return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"


def formatar_nit(d: str) -> str:
    return f"{d[:3]}.{d[3:8]}.{d[8:10]}-{d[10]}"


def invalidar(d: str) -> str:
    return d[:-1] + str((int(d[-1]) + 1) % 10)


@pytest.mark.parametrize("semente", range(20))
def test_cpf_gerado_e_valido(semente: int) -> None:
    cpf = gerar_cpf(semente)
    assert check_pii.cpf_valido(cpf)
    assert not check_pii.cpf_valido(invalidar(cpf))


@pytest.mark.parametrize("semente", range(20))
def test_nit_gerado_e_valido(semente: int) -> None:
    nit = gerar_nit(semente)
    assert check_pii.nit_valido(nit)
    assert not check_pii.nit_valido(invalidar(nit))


def test_digitos_repetidos_nao_sao_documento() -> None:
    assert not check_pii.cpf_valido("1" * 11)
    assert not check_pii.nit_valido("0" * 11)


@pytest.mark.parametrize(
    "texto",
    [
        "segurado {f}",
        "cpf={d}",
        "{d},2020-01-01,1412.00",
    ],
)
def test_detecta_cpf_em_varios_formatos(texto: str) -> None:
    cpf = gerar_cpf(1)
    linha = texto.format(f=formatar_cpf(cpf), d=cpf)
    tipos = [t for t, _ in check_pii.procurar_na_linha(linha)]
    assert tipos and tipos[0] in {"CPF", "NIT/PIS"}


def test_detecta_nit_formatado() -> None:
    nit = gerar_nit(3)
    assert check_pii.procurar_na_linha(f"NIT {formatar_nit(nit)}") == [("NIT/PIS", nit)]


def test_ignora_numero_com_dv_invalido() -> None:
    cpf = invalidar(gerar_cpf(2))
    if check_pii.nit_valido(cpf):  # coincidência possível entre os dois algoritmos
        pytest.skip("número inválido como CPF é válido como NIT")
    assert check_pii.procurar_na_linha(formatar_cpf(cpf)) == []


def test_ignora_digitos_dentro_de_hash_ou_decimal() -> None:
    cpf = gerar_cpf(4)
    assert check_pii.procurar_na_linha(f"sha256=ab{cpf}cd") == []
    assert check_pii.procurar_na_linha(f"valor 0.{cpf}") == []


def test_comentario_pii_ignore() -> None:
    cpf = gerar_cpf(5)
    assert check_pii.procurar_na_linha(f"{cpf}  # pii:ignore falso positivo") == []


def test_mascara_nao_expoe_numero() -> None:
    assert check_pii.mascarar("12345678901") == "*********01"


def test_arquivo_com_cpf_e_bloqueado(tmp_path: Path) -> None:
    cpf = gerar_cpf(6)
    arquivo = tmp_path / "notas.md"
    arquivo.write_text(f"linha 1\nCPF {formatar_cpf(cpf)}\n", encoding="utf-8")
    achados = check_pii.verificar_arquivo(arquivo)
    assert len(achados) == 1
    assert achados[0].linha == 2
    assert cpf not in str(achados[0])


def test_arquivo_limpo_passa(tmp_path: Path) -> None:
    arquivo = tmp_path / "ok.py"
    arquivo.write_text("identificador = 'SINT-000001'\n", encoding="utf-8")
    assert check_pii.verificar_arquivo(arquivo) == []


def test_pdf_fora_de_fixtures_e_bloqueado(tmp_path: Path) -> None:
    arquivo = tmp_path / "cnis.pdf"
    arquivo.write_bytes(b"%PDF-1.7")
    achados = check_pii.verificar_arquivo(arquivo)
    assert achados and achados[0].tipo == "DOCUMENTO"


def test_fixture_sintetica(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    pasta = Path(check_pii.PASTA_SINTETICA)
    pasta.mkdir(parents=True)

    rotulada = pasta / "cnis_a.csv"
    rotulada.write_text("# DADOS SINTETICOS\nSINT-000001,2020-01\n", encoding="utf-8")
    assert check_pii.verificar_arquivo(rotulada) == []

    sem_rotulo = pasta / "cnis_b.csv"
    sem_rotulo.write_text("SINT-000002,2020-01\n", encoding="utf-8")
    assert check_pii.verificar_arquivo(sem_rotulo)[0].tipo == "ROTULO"

    com_cpf = pasta / "cnis_c.csv"
    com_cpf.write_text(f"# DADOS SINTETICOS\n{gerar_cpf(7)}\n", encoding="utf-8")
    assert check_pii.verificar_arquivo(com_cpf)[0].tipo.startswith(("CPF", "NIT"))

    pdf_ok = pasta / "sintetico_cnis.pdf"
    pdf_ok.write_bytes(b"%PDF-1.7")
    assert check_pii.verificar_arquivo(pdf_ok) == []

    pdf_sem_prefixo = pasta / "cnis.pdf"
    pdf_sem_prefixo.write_bytes(b"%PDF-1.7")
    assert check_pii.verificar_arquivo(pdf_sem_prefixo)[0].tipo == "DOCUMENTO"


def test_main_retorna_1_e_nao_imprime_numero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    cpf = gerar_cpf(8)
    arquivo = tmp_path / "vazou.txt"
    arquivo.write_text(cpf, encoding="utf-8")
    assert check_pii.main([str(arquivo)]) == 1
    saida = capsys.readouterr()
    assert cpf not in saida.err + saida.out


def test_main_retorna_0_sem_achados(tmp_path: Path) -> None:
    arquivo = tmp_path / "limpo.txt"
    arquivo.write_text("nada aqui", encoding="utf-8")
    assert check_pii.main([str(arquivo)]) == 0
