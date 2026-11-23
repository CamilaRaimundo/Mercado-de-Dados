"""Download da base do State of Data Brazil, numa versão fixada.

Fonte: State of Data Brazil, edições 2019 a 2025/26, Data Hackers (em
parceria com a Bain & Company a partir de 2021), repositório
github.com/data-hackers-br/state-of-data-brazil. Dados sob licença CC BY-NC-SA
4.0.

A licença pede que base derivada seja publicada pela mesma licença. Por isso
a base não entra neste repositório: o projeto baixa os arquivos de um commit
fixo e confere o SHA-256 de cada um. Se a Data Hackers publicar uma versão
nova, o hash não bate e o download para, em vez de mudar os números do
portfólio sem ninguém saber. Só as análises (tabelas agregadas) ficam aqui.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

import httpx
import pandas as pd

HOST_PERMITIDO = "raw.githubusercontent.com"
COMMIT = "e8620de865958f99b71108c02e6e6022388a6b00"
BASE = f"https://{HOST_PERMITIDO}/data-hackers-br/state-of-data-brazil/{COMMIT}/"
LIMITE_DE_BYTES = 40 * 1024 * 1024

COLUNAS = (
    "edicao",
    "nivel",
    "cargo_grupo",
    "modelo_atual",
    "vinculo",
    "uso_ia_generativa",
    "sal_min",
    "sal_max",
)


@dataclass(frozen=True)
class Arquivo:
    caminho: str
    sha256: str

    @property
    def nome(self) -> str:
        return self.caminho.rsplit("/", 1)[-1]

    @property
    def url(self) -> str:
        return BASE + self.caminho


BASE_HARMONIZADA = Arquivo(
    "data/harmonized/state_of_data_harmonized.csv",
    "1ce5c1e60f9b50e41016165179b5a6175e2b35987845d2bd93a285e601667d47",
)
IPCA = Arquivo(
    "data/reference/ipca_mensal.json",
    "b47be9b5fa6643d72ee763eebc73bd65ba2cebcdc80cdfc7fa3d78f647bd08b7",
)
ARQUIVOS = (BASE_HARMONIZADA, IPCA)


class OrigemNaoPermitida(ValueError):
    """URL fora do repositório da fonte."""


class HashDivergente(ValueError):
    """O arquivo baixado não é a versão fixada."""


class BaseInvalida(ValueError):
    """Faltam colunas que a análise usa."""


def conferir_origem(url: str) -> None:
    partes = urlparse(url)
    if partes.scheme != "https" or partes.hostname != HOST_PERMITIDO:
        raise OrigemNaoPermitida(url)


def _sha256(conteudo: bytes) -> str:
    return hashlib.sha256(conteudo).hexdigest()


def baixar(pasta: Path, cliente: httpx.Client | None = None) -> list[Path]:
    """Baixa o que falta e confere o hash de tudo, inclusive do que já estava lá."""
    pasta.mkdir(parents=True, exist_ok=True)
    proprio = cliente is None
    http = cliente or httpx.Client(timeout=httpx.Timeout(60.0), follow_redirects=False)
    caminhos = []
    try:
        for arquivo in ARQUIVOS:
            destino = pasta / arquivo.nome
            if not destino.exists():
                conferir_origem(arquivo.url)
                resposta = http.get(arquivo.url)
                resposta.raise_for_status()
                if len(resposta.content) > LIMITE_DE_BYTES:
                    raise HashDivergente(f"{arquivo.nome} maior que o esperado")
                if _sha256(resposta.content) != arquivo.sha256:
                    raise HashDivergente(f"{arquivo.nome} não é a versão fixada")
                destino.write_bytes(resposta.content)
            elif _sha256(destino.read_bytes()) != arquivo.sha256:
                raise HashDivergente(f"{destino} foi alterado depois do download")
            caminhos.append(destino)
    finally:
        if proprio:
            http.close()
    return caminhos


def ler_base(pasta: Path) -> pd.DataFrame:
    tabela = pd.read_csv(pasta / BASE_HARMONIZADA.nome, low_memory=False, encoding="utf-8")
    faltando = [c for c in COLUNAS if c not in tabela.columns]
    if faltando:
        raise BaseInvalida(f"colunas ausentes: {', '.join(faltando)}")
    return tabela[list(COLUNAS)].astype({"edicao": str})


def ler_ipca(pasta: Path) -> dict[str, float]:
    dados = json.loads((pasta / IPCA.nome).read_text(encoding="utf-8"))
    return {str(mes): float(valor) for mes, valor in dados["mensal"].items()}
