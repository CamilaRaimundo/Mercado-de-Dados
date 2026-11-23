"""Correção pelo IPCA.

Comparar o salário de 2021 com o de 2025 em reais correntes mistura aumento
de salário com inflação: no período, o IPCA acumulado passou de 25%. O fator
de correção leva um valor de um mês para outro multiplicando a variação de
cada mês intermediário:

    fator = (1 + i₁) × (1 + i₂) × ... × (1 + iₙ)

A variação do próprio mês de origem não entra (o valor já é daquele mês); a
do mês de destino entra.
"""

from __future__ import annotations

from collections.abc import Mapping

import pandas as pd


def fator_de_correcao(ipca_mensal: Mapping[str, float], de: str, para: str) -> float:
    origem, destino = pd.Period(de, "M"), pd.Period(para, "M")
    if destino < origem:
        raise ValueError("o destino vem antes da origem")
    fator = 1.0
    mes = origem + 1
    while mes <= destino:
        chave = str(mes)
        if chave not in ipca_mensal:
            raise KeyError(f"IPCA sem o mês {chave}")
        fator *= 1 + ipca_mensal[chave] / 100
        mes += 1
    return fator
