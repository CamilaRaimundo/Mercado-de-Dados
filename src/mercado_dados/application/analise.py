"""As perguntas do projeto, respondidas sobre a base do State of Data.

Recorte: quem informou faixa de salário e trabalha para empresa no Brasil
(quem mora fora ganha em outra moeda), nas edições de 2021 em diante, que
têm nível de senioridade e modelo de trabalho.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import pandas as pd

from mercado_dados.domain.faixas import Estimativa, mediana_agrupada, suprimir
from mercado_dados.domain.inflacao import fator_de_correcao

# Mês do meio da coleta de cada edição (todas coletam de outubro a dezembro).
MES_DA_EDICAO = {
    "2021": "2021-11",
    "2022": "2022-11",
    "2023": "2023-11",
    "2024-2025": "2024-11",
    "2025-2026": "2025-11",
}
EDICAO_ATUAL = "2025-2026"
CARGOS: tuple[str, ...] = (
    "Analista de BI",
    "Analista de Dados",
    "Analytics Engineer",
    "Cientista de Dados",
    "Engenheiro(a) de Dados",
    "Eng. de ML / IA",
)
NIVEIS: tuple[str, ...] = ("Júnior", "Pleno", "Sênior", "Especialista/Staff+")
TRILHA: tuple[tuple[str, str], ...] = (
    ("Analista de BI", "Júnior"),
    ("Analista de BI", "Pleno"),
    ("Analista de BI", "Sênior"),
    ("Cientista de Dados", "Pleno"),
    ("Cientista de Dados", "Sênior"),
)


def preparar(base: pd.DataFrame) -> pd.DataFrame:
    recorte = base[
        base["edicao"].isin(MES_DA_EDICAO)
        & base["sal_min"].notna()
        & base["sal_max"].notna()
        & (base["vinculo"] != "Mora no exterior")
    ]
    return recorte.reset_index(drop=True)


@dataclass(frozen=True)
class Celula:
    cargo: str
    nivel: str
    estimativa: Estimativa | None

    @property
    def publicada(self) -> bool:
        return self.estimativa is not None


def _estimar(grupo: pd.DataFrame) -> Estimativa | None:
    if suprimir(len(grupo)):
        return None
    return mediana_agrupada(grupo["sal_min"], grupo["sal_max"])


def salario_por_cargo_e_nivel(base: pd.DataFrame, edicao: str = EDICAO_ATUAL) -> list[Celula]:
    da_edicao = base[base["edicao"] == edicao]
    return [
        Celula(
            cargo,
            nivel,
            _estimar(
                da_edicao[(da_edicao["cargo_grupo"] == cargo) & (da_edicao["nivel"] == nivel)]
            ),
        )
        for cargo in CARGOS
        for nivel in NIVEIS
    ]


@dataclass(frozen=True)
class PontoReal:
    edicao: str
    respostas: int
    mediana_nominal: float | None
    mediana_real: float | None


def evolucao_real(
    base: pd.DataFrame,
    ipca: Mapping[str, float],
    cargo: str,
    nivel: str,
    destino: str = MES_DA_EDICAO[EDICAO_ATUAL],
) -> list[PontoReal]:
    """Mediana de cada edição, em reais do mês de destino."""
    pontos = []
    for edicao, mes in MES_DA_EDICAO.items():
        grupo = base[
            (base["edicao"] == edicao) & (base["cargo_grupo"] == cargo) & (base["nivel"] == nivel)
        ]
        estimativa = _estimar(grupo)
        if estimativa is None or estimativa.aberta:
            pontos.append(PontoReal(edicao, len(grupo), None, None))
            continue
        fator = fator_de_correcao(ipca, mes, destino)
        pontos.append(PontoReal(edicao, len(grupo), estimativa.valor, estimativa.valor * fator))
    return pontos


def fracao_remota(base: pd.DataFrame) -> dict[str, float]:
    """Parte de quem informou o modelo de trabalho que está 100% remoto, por edição."""
    com_modelo = base[base["modelo_atual"].notna()]
    return {
        str(edicao): float((grupo["modelo_atual"] == "Remoto").mean())
        for edicao, grupo in com_modelo.groupby("edicao")
    }


def fracao_remota_por_cargo(base: pd.DataFrame, edicao: str = EDICAO_ATUAL) -> dict[str, float]:
    da_edicao = base[(base["edicao"] == edicao) & base["modelo_atual"].notna()]
    saida = {}
    for cargo in CARGOS:
        grupo = da_edicao[da_edicao["cargo_grupo"] == cargo]
        if not suprimir(len(grupo)):
            saida[cargo] = float((grupo["modelo_atual"] == "Remoto").mean())
    return saida


def fracao_com_ia(base: pd.DataFrame, edicao: str = EDICAO_ATUAL) -> dict[str, float]:
    """Parte de quem respondeu sobre IA generativa que usa alguma no trabalho."""
    da_edicao = base[(base["edicao"] == edicao) & base["uso_ia_generativa"].notna()]
    usa = da_edicao["uso_ia_generativa"].str.startswith("Utilizo")
    saida = {"todos": float(usa.mean())}
    for cargo in CARGOS:
        grupo = usa[da_edicao["cargo_grupo"] == cargo]
        if not suprimir(len(grupo)):
            saida[cargo] = float(grupo.mean())
    return saida


def trilha(celulas: Sequence[Celula]) -> list[Celula]:
    """Os degraus da carreira de BI para ciência de dados, na ordem."""
    por_chave = {(c.cargo, c.nivel): c for c in celulas}
    return [por_chave[chave] for chave in TRILHA if chave in por_chave]
