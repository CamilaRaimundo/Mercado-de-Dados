"""Base sintética no formato harmonizado do State of Data.

Dados simulados: as faixas e as categorias são as da pesquisa, mas cada
resposta é sorteada. Serve para os testes não dependerem do download.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

FAIXAS = [
    (0.0, 1000.0),
    (1000.0, 2000.0),
    (2000.0, 3000.0),
    (3000.0, 4000.0),
    (4000.0, 6000.0),
    (6000.0, 8000.0),
    (8000.0, 12000.0),
    (12000.0, 16000.0),
    (16000.0, 20000.0),
    (20000.0, 25000.0),
    (25000.0, 30000.0),
    (30000.0, 40000.0),
    (40000.0, float("inf")),
]


def gerar_base(respostas_por_edicao: int = 1500, semente: int = 3) -> pd.DataFrame:
    rng = np.random.default_rng(semente)
    linhas = []
    for edicao in ("2019", "2021", "2022", "2023", "2024-2025", "2025-2026"):
        for _ in range(respostas_por_edicao):
            nivel = rng.choice(["Júnior", "Pleno", "Sênior", "Especialista/Staff+"])
            degrau = {"Júnior": 3, "Pleno": 5, "Sênior": 7, "Especialista/Staff+": 8}[str(nivel)]
            faixa = int(np.clip(degrau + rng.integers(-1, 2), 0, len(FAIXAS) - 1))
            linhas.append(
                {
                    "edicao": edicao,
                    "nivel": nivel,
                    "cargo_grupo": rng.choice(["Analista de BI", "Cientista de Dados"]),
                    "modelo_atual": rng.choice(["Remoto", "Presencial", "Híbrido fixo"]),
                    "vinculo": rng.choice(
                        ["Mora no Brasil, empresa brasileira", "Mora no exterior"], p=[0.95, 0.05]
                    ),
                    "uso_ia_generativa": rng.choice(
                        ["Utilizo apenas soluções gratuitas", "Não utilizo nenhum tipo"],
                        p=[0.8, 0.2],
                    ),
                    "sal_min": FAIXAS[faixa][0],
                    "sal_max": FAIXAS[faixa][1],
                }
            )
    return pd.DataFrame(linhas)


IPCA_ZERO = {str(p): 0.0 for p in pd.period_range("2021-01", "2025-12", freq="M")}


@pytest.fixture(scope="session")
def base() -> pd.DataFrame:
    return gerar_base()


@pytest.fixture
def pasta_com_dados(tmp_path: Path, base: pd.DataFrame) -> Path:
    base.to_csv(tmp_path / "state_of_data_harmonized.csv", index=False, encoding="utf-8")
    (tmp_path / "ipca_mensal.json").write_text(json.dumps({"mensal": IPCA_ZERO}), encoding="utf-8")
    return tmp_path
