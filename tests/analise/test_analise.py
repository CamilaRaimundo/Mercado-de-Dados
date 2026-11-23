"""As análises sobre a base sintética, e a linha de comando de ponta a ponta."""

from __future__ import annotations

import json

import pandas as pd
import pytest
from typer.testing import CliRunner

from mercado_dados.application.analise import (
    CARGOS,
    NIVEIS,
    TRILHA,
    evolucao_real,
    fracao_com_ia,
    fracao_remota,
    fracao_remota_por_cargo,
    preparar,
    salario_por_cargo_e_nivel,
    trilha,
)
from mercado_dados.cli import app

IPCA_DEZ_POR_CENTO_NUM_MES = {
    str(p): (10.0 if str(p) == "2025-11" else 0.0)
    for p in pd.period_range("2021-01", "2025-12", freq="M")
}


@pytest.fixture(scope="module")
def recorte(base):
    return preparar(base)


def test_recorte_tira_exterior_sem_salario_e_2019(base):
    sujo = pd.concat([base, base.head(5).assign(sal_min=float("nan"))])
    recorte = preparar(sujo)
    assert "2019" not in set(recorte["edicao"])
    assert (recorte["vinculo"] != "Mora no exterior").all()
    assert recorte["sal_min"].notna().all()


def test_uma_celula_por_cargo_e_nivel_e_pequena_suprimida(recorte):
    celulas = salario_por_cargo_e_nivel(recorte)
    assert len(celulas) == len(CARGOS) * len(NIVEIS)
    sem_resposta = [c for c in celulas if c.cargo == "Analytics Engineer"]
    assert sem_resposta and not any(c.publicada for c in sem_resposta)
    publicadas = [c for c in celulas if c.publicada]
    assert all(c.estimativa is not None and c.estimativa.respostas >= 30 for c in publicadas)


def test_senioridade_maior_ganha_mais(recorte):
    celulas = {(c.cargo, c.nivel): c for c in salario_por_cargo_e_nivel(recorte)}
    junior = celulas[("Analista de BI", "Júnior")].estimativa
    senior = celulas[("Analista de BI", "Sênior")].estimativa
    assert junior is not None and senior is not None
    assert junior.valor < senior.valor


def test_correcao_pelo_ipca(recorte):
    pontos = evolucao_real(recorte, IPCA_DEZ_POR_CENTO_NUM_MES, "Analista de BI", "Pleno")
    por_edicao = {p.edicao: p for p in pontos}
    # Só a edição de 2025/26 está no próprio mês de destino; as anteriores
    # atravessam novembro de 2025 e ganham os 10%.
    atual, antiga = por_edicao["2025-2026"], por_edicao["2021"]
    assert atual.mediana_real == pytest.approx(atual.mediana_nominal)
    assert antiga.mediana_real == pytest.approx(antiga.mediana_nominal * 1.10)


def test_edicao_sem_resposta_fica_sem_numero(recorte):
    pontos = evolucao_real(recorte, IPCA_DEZ_POR_CENTO_NUM_MES, "Eng. de ML / IA", "Pleno")
    assert all(p.mediana_real is None for p in pontos)


def test_fracoes_a_mao():
    base = pd.DataFrame(
        {
            "edicao": ["2025-2026"] * 40,
            "cargo_grupo": ["Analista de BI"] * 40,
            "modelo_atual": ["Remoto"] * 10 + ["Presencial"] * 30,
            "uso_ia_generativa": ["Utilizo apenas soluções gratuitas"] * 30
            + ["Não utilizo nenhum tipo"] * 10,
        }
    )
    assert fracao_remota(base) == {"2025-2026": 0.25}
    assert fracao_remota_por_cargo(base) == {"Analista de BI": 0.25}
    assert fracao_com_ia(base) == {"todos": 0.75, "Analista de BI": 0.75}


def test_trilha_segue_a_ordem_da_carreira(recorte):
    degraus = trilha(salario_por_cargo_e_nivel(recorte))
    assert [(c.cargo, c.nivel) for c in degraus] == list(TRILHA)


def test_linha_de_comando_grava_so_agregados(pasta_com_dados, tmp_path):
    destino = tmp_path / "resultados.json"
    runner = CliRunner()
    saida = runner.invoke(
        app, ["analisar", "--pasta", str(pasta_com_dados), "--resultados", str(destino)]
    )
    assert saida.exit_code == 0, saida.output
    dados = json.loads(destino.read_text(encoding="utf-8"))
    assert dados["recorte"]["respostas_na_edicao_atual"] > 0
    assert "commit" in dados["dados"]
    # Nenhuma resposta individual sai no arquivo: só célula agregada.
    assert all("respostas" in c or not c["publicada"] for c in dados["salario_por_cargo_e_nivel"])
    assert "sal_min" not in json.dumps(dados)
