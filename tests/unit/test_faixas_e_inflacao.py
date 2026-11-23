"""Mediana de faixa, bootstrap, supressão e IPCA, conferidos à mão."""

from __future__ import annotations

from typing import ClassVar

import pytest

from mercado_dados.domain.faixas import MINIMO_POR_CELULA, mediana_agrupada, suprimir
from mercado_dados.domain.inflacao import fator_de_correcao


def _repetir(faixas: list[tuple[float, float, int]]) -> tuple[list[float], list[float]]:
    minimos, maximos = [], []
    for inicio, fim, n in faixas:
        minimos += [inicio] * n
        maximos += [fim] * n
    return minimos, maximos


class TestMedianaAgrupada:
    def test_mediana_no_fim_exato_de_uma_faixa(self):
        # 10 respostas: 2, 3 e 5. A 5ª pessoa fecha a segunda faixa: 1000 + 3/3 × 1000.
        e = mediana_agrupada(*_repetir([(0, 1000, 2), (1000, 2000, 3), (2000, 3000, 5)]))
        assert e.valor == pytest.approx(2000.0)
        assert e.respostas == 10
        assert not e.aberta

    def test_mediana_interpolada_dentro_da_faixa(self):
        # 2, 2 e 6: metade = 5, acumulado antes = 4. 2000 + (5 - 4)/6 × 1000 = 2166,67.
        e = mediana_agrupada(*_repetir([(0, 1000, 2), (1000, 2000, 2), (2000, 3000, 6)]))
        assert e.valor == pytest.approx(2166.6667, abs=1e-3)

    def test_ordem_das_respostas_nao_importa(self):
        minimos, maximos = _repetir([(0, 1000, 2), (1000, 2000, 2), (2000, 3000, 6)])
        invertida = mediana_agrupada(minimos[::-1], maximos[::-1])
        assert invertida.valor == pytest.approx(2166.6667, abs=1e-3)

    def test_pessoa_do_meio_na_faixa_aberta_vira_acima_de(self):
        e = mediana_agrupada(*_repetir([(0, 1000, 1), (1000, 40000, 1), (40000, float("inf"), 5)]))
        assert e.aberta
        assert e.valor == 40000.0

    def test_intervalo_contem_a_estimativa_e_repete_com_a_semente(self):
        dados = _repetir([(0, 1000, 20), (1000, 2000, 30), (2000, 3000, 50)])
        a, b = mediana_agrupada(*dados), mediana_agrupada(*dados)
        assert a.ic_baixo <= a.valor <= a.ic_alto
        assert (a.ic_baixo, a.ic_alto) == (b.ic_baixo, b.ic_alto)

    def test_mais_respostas_estreitam_o_intervalo(self):
        poucas = mediana_agrupada(*_repetir([(0, 1000, 10), (1000, 2000, 10), (2000, 3000, 10)]))
        muitas = mediana_agrupada(
            *_repetir([(0, 1000, 1000), (1000, 2000, 1000), (2000, 3000, 1000)])
        )
        assert (muitas.ic_alto - muitas.ic_baixo) < (poucas.ic_alto - poucas.ic_baixo) / 3

    @pytest.mark.parametrize(
        ("minimos", "maximos"),
        [
            ([], []),
            ([0.0], [0.0, 1.0]),
            ([1000.0], [500.0]),
            ([float("nan")], [1000.0]),
            ([0.0, 500.0], [1000.0, 2000.0]),
        ],
    )
    def test_faixa_invalida_e_recusada(self, minimos, maximos):
        with pytest.raises(ValueError):
            mediana_agrupada(minimos, maximos)


def test_supressao_de_celula_pequena():
    assert suprimir(MINIMO_POR_CELULA - 1)
    assert not suprimir(MINIMO_POR_CELULA)


class TestInflacao:
    IPCA: ClassVar[dict[str, float]] = {"2021-12": 1.0, "2022-01": 2.0, "2022-02": 0.5}

    def test_fator_a_mao(self):
        # De novembro a janeiro entram dezembro e janeiro: 1,01 × 1,02.
        assert fator_de_correcao(self.IPCA, "2021-11", "2022-01") == pytest.approx(1.0302)

    def test_mesmo_mes_nao_corrige(self):
        assert fator_de_correcao(self.IPCA, "2022-01", "2022-01") == 1.0

    def test_mes_sem_ipca_e_erro(self):
        with pytest.raises(KeyError):
            fator_de_correcao(self.IPCA, "2022-01", "2022-04")

    def test_destino_antes_da_origem_e_recusado(self):
        with pytest.raises(ValueError):
            fator_de_correcao(self.IPCA, "2022-02", "2021-12")
