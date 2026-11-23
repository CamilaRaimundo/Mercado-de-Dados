"""Download fixado: origem fechada, hash conferido, arquivo alterado detectado."""

from __future__ import annotations

import hashlib

import httpx
import pandas as pd
import pytest

from mercado_dados.infrastructure import fonte
from mercado_dados.infrastructure.fonte import (
    Arquivo,
    BaseInvalida,
    HashDivergente,
    OrigemNaoPermitida,
    baixar,
    conferir_origem,
    ler_base,
)

CONTEUDO = b"edicao,nivel\n2025-2026,Pleno\n"


@pytest.fixture
def arquivo_de_teste(monkeypatch):
    arquivo = Arquivo("data/teste.csv", hashlib.sha256(CONTEUDO).hexdigest())
    monkeypatch.setattr(fonte, "ARQUIVOS", (arquivo,))
    return arquivo


def _cliente(conteudo: bytes, chamadas: list[str]) -> httpx.Client:
    def responder(pedido: httpx.Request) -> httpx.Response:
        chamadas.append(str(pedido.url))
        return httpx.Response(200, content=conteudo)

    return httpx.Client(transport=httpx.MockTransport(responder))


def test_url_aponta_para_o_commit_fixado():
    assert fonte.COMMIT in fonte.BASE_HARMONIZADA.url
    assert fonte.BASE_HARMONIZADA.nome == "state_of_data_harmonized.csv"


@pytest.mark.parametrize(
    "url", ["http://raw.githubusercontent.com/x", "https://exemplo.com/x", "ftp://x/y"]
)
def test_origem_fora_da_lista_e_recusada(url):
    with pytest.raises(OrigemNaoPermitida):
        conferir_origem(url)


def test_baixa_confere_e_nao_baixa_de_novo(tmp_path, arquivo_de_teste):
    chamadas: list[str] = []
    with _cliente(CONTEUDO, chamadas) as cliente:
        baixar(tmp_path, cliente)
        baixar(tmp_path, cliente)
    assert (tmp_path / "teste.csv").read_bytes() == CONTEUDO
    assert len(chamadas) == 1


def test_versao_diferente_nao_e_gravada(tmp_path, arquivo_de_teste):
    with _cliente(b"outra versao", []) as cliente, pytest.raises(HashDivergente):
        baixar(tmp_path, cliente)
    assert not (tmp_path / "teste.csv").exists()


def test_arquivo_grande_demais_e_recusado(tmp_path, arquivo_de_teste, monkeypatch):
    monkeypatch.setattr(fonte, "LIMITE_DE_BYTES", 5)
    with _cliente(CONTEUDO, []) as cliente, pytest.raises(HashDivergente, match="maior"):
        baixar(tmp_path, cliente)


def test_arquivo_alterado_depois_do_download_e_detectado(tmp_path, arquivo_de_teste):
    (tmp_path / "teste.csv").write_bytes(b"mexido")
    with pytest.raises(HashDivergente, match="alterado"):
        baixar(tmp_path, httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(500))))


def test_base_sem_coluna_e_recusada(tmp_path):
    pd.DataFrame({"edicao": ["2025-2026"]}).to_csv(tmp_path / "state_of_data_harmonized.csv")
    with pytest.raises(BaseInvalida, match="sal_min"):
        ler_base(tmp_path)
