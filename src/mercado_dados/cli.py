"""Linha de comando do Mercado de Dados.

python -m mercado_dados baixar      baixa a versão fixada do State of Data e confere o SHA-256
p8 analisar    salário por cargo e nível, evolução real, remoto e IA; grava os resultados
"""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Annotated, Any

import typer
from rich.console import Console
from rich.table import Table

from mercado_dados.application.analise import (
    CARGOS,
    EDICAO_ATUAL,
    Celula,
    evolucao_real,
    fracao_com_ia,
    fracao_remota,
    fracao_remota_por_cargo,
    preparar,
    salario_por_cargo_e_nivel,
    trilha,
)
from mercado_dados.infrastructure.fonte import COMMIT, baixar, ler_base, ler_ipca
from shared.execucao import atual, medir
from shared.registro import configurar
from shared.resultados import gravar_resultados

app = typer.Typer(
    help="Mercado de dados no Brasil (State of Data, Data Hackers).",
    no_args_is_help=True,
    add_completion=False,
)
console = Console()
PASTA = Path("data")


@app.callback()
def principal(verboso: Annotated[bool, typer.Option("--verboso", "-v")] = False) -> None:
    configurar("DEBUG" if verboso else "WARNING")


@app.command("baixar")
def baixar_comando(pasta: Annotated[Path, typer.Option()] = PASTA) -> None:
    """Baixa a base harmonizada e o IPCA do commit fixado."""
    for caminho in baixar(pasta):
        console.print(f"ok: {caminho}")


def _reais(valor: float) -> str:
    return f"R$ {valor:,.0f}".replace(",", ".")


def _celula_json(celula: Celula) -> dict[str, Any]:
    if celula.estimativa is None:
        return {"cargo": celula.cargo, "nivel": celula.nivel, "publicada": False}
    return {
        "cargo": celula.cargo,
        "nivel": celula.nivel,
        "publicada": True,
        **asdict(celula.estimativa),
    }


@app.command("analisar")
@medir("mercado_dados", "analisar")
def analisar_comando(
    pasta: Annotated[Path, typer.Option()] = PASTA,
    resultados: Annotated[Path, typer.Option()] = Path("resultados/resultados.json"),
) -> None:
    """Roda as análises sobre a base baixada e grava os agregados."""
    base = preparar(ler_base(pasta))
    atual().contar("respondentes", len(base))
    ipca = ler_ipca(pasta)
    celulas = salario_por_cargo_e_nivel(base)

    tabela = Table(title=f"Mediana salarial estimada, edição {EDICAO_ATUAL}")
    tabela.add_column("cargo")
    for nivel in ("Júnior", "Pleno", "Sênior", "Especialista/Staff+"):
        tabela.add_column(nivel, justify="right")
    for cargo in CARGOS:
        linha = []
        for c in celulas:
            if c.cargo != cargo:
                continue
            if c.estimativa is None:
                linha.append("n < 30")
            elif c.estimativa.aberta:
                linha.append(f"acima de {_reais(c.estimativa.valor)}")
            else:
                linha.append(_reais(c.estimativa.valor))
        tabela.add_row(cargo, *linha)
    console.print(tabela)

    evolucao = {
        f"{cargo} | {nivel}": [asdict(p) for p in evolucao_real(base, ipca, cargo, nivel)]
        for cargo in ("Analista de BI", "Analista de Dados", "Cientista de Dados")
        for nivel in ("Júnior", "Pleno", "Sênior")
    }
    gravar_resultados(
        {
            "projeto": "Mercado-de-Dados",
            "dados": (
                "reais: State of Data Brazil, Data Hackers e Bain & Company, CC BY-NC-SA 4.0, "
                f"commit {COMMIT}"
            ),
            "recorte": {
                "edicoes": sorted(base["edicao"].unique().tolist()),
                "respostas_no_recorte": len(base),
                "respostas_na_edicao_atual": int((base["edicao"] == EDICAO_ATUAL).sum()),
            },
            "salario_por_cargo_e_nivel": [_celula_json(c) for c in celulas],
            "trilha_de_carreira": [_celula_json(c) for c in trilha(celulas)],
            "evolucao_real_em_reais_de_2025_11": evolucao,
            "remoto_por_edicao": fracao_remota(base),
            "remoto_por_cargo": fracao_remota_por_cargo(base),
            "uso_de_ia_generativa": fracao_com_ia(base),
        },
        resultados,
    )
