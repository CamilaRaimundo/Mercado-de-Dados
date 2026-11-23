"""Mediana de salário a partir de faixas.

A pesquisa não pergunta o salário exato, pergunta a faixa ("de R$ 8.001 a R$
12.000"). Tirar a média do ponto central de cada faixa é o atalho comum, e
erra: a faixa mais alta é aberta ("acima de R$ 40.001") e não tem centro, e a
média puxa para cima com poucas respostas altas.

Aqui a estimativa é a **mediana de dado agrupado**: acha a faixa onde está a
pessoa do meio e interpola dentro dela, supondo as respostas espalhadas por
igual na faixa:

    mediana = início + (n/2 - acumulado antes) / n da faixa × largura

Se a pessoa do meio cair na faixa aberta, não existe número honesto, e a
estimativa diz "acima de" o início da faixa.

O intervalo de confiança vem de bootstrap. Como cada pessoa é só uma faixa,
reamostrar pessoas é o mesmo que sortear a contagem de cada faixa por uma
multinomial, o que faz 2.000 reamostragens em milissegundos.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike

MINIMO_POR_CELULA = 30


@dataclass(frozen=True)
class Estimativa:
    valor: float
    aberta: bool
    ic_baixo: float
    ic_alto: float
    respostas: int


def _faixas(minimos: ArrayLike, maximos: ArrayLike) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    a = np.asarray(minimos, dtype=float)
    b = np.asarray(maximos, dtype=float)
    if a.shape != b.shape or a.size == 0:
        raise ValueError("mínimos e máximos precisam ter o mesmo tamanho e não ser vazios")
    if np.isnan(a).any() or np.isnan(b).any() or (b <= a).any():
        raise ValueError("cada faixa precisa de início e fim, com o fim maior que o início")
    pares, contagem = np.unique(np.column_stack([a, b]), axis=0, return_counts=True)
    ordem = np.argsort(pares[:, 0])
    pares, contagem = pares[ordem], contagem[ordem]
    if (pares[1:, 0] < pares[:-1, 1]).any():
        raise ValueError("as faixas se sobrepõem")
    return pares[:, 0], pares[:, 1], contagem


def _mediana(inicio: np.ndarray, fim: np.ndarray, contagem: np.ndarray) -> np.ndarray:
    """Mediana agrupada para cada linha de `contagem` (forma: reamostras × faixas)."""
    total = contagem.sum(axis=1, keepdims=True)
    acumulado = np.cumsum(contagem, axis=1)
    metade = total / 2
    faixa = (acumulado < metade).sum(axis=1)
    linhas = np.arange(contagem.shape[0])
    antes = np.where(faixa > 0, acumulado[linhas, np.maximum(faixa - 1, 0)], 0)
    n_faixa = contagem[linhas, faixa]
    largura = fim[faixa] - inicio[faixa]
    with np.errstate(invalid="ignore"):
        valor = inicio[faixa] + (metade[:, 0] - antes) / n_faixa * largura
    return np.where(np.isinf(fim[faixa]), np.inf, valor)


def mediana_agrupada(
    minimos: ArrayLike,
    maximos: ArrayLike,
    reamostras: int = 2000,
    semente: int = 20261016,
) -> Estimativa:
    inicio, fim, contagem = _faixas(minimos, maximos)
    total = int(contagem.sum())
    pontual = float(_mediana(inicio, fim, contagem[np.newaxis, :])[0])
    aberta = math.isinf(pontual)
    rng = np.random.default_rng(semente)
    sorteios = rng.multinomial(total, contagem / total, size=reamostras)
    distribuicao = _mediana(inicio, fim, sorteios)
    baixo, alto = np.quantile(distribuicao, [0.025, 0.975])
    valor = float(inicio[-1]) if aberta else pontual
    return Estimativa(valor, aberta, float(baixo), float(alto), total)


def suprimir(respostas: int) -> bool:
    """Célula com poucas respostas não é publicada.

    Duas razões: a mediana de 12 pessoas não diz nada sobre o mercado, e uma
    célula pequena (cargo raro, nível alto, estado pequeno) ajuda a
    reidentificar quem respondeu.
    """
    return respostas < MINIMO_POR_CELULA
