"""Baixa a versão fixada de verdade e confere que ela é a que o projeto espera.

Marcado como `live`: precisa de internet. Roda com
`uv run pytest -m live p8-mercado-de-dados`.
"""

from __future__ import annotations

import pytest

from mercado_dados.infrastructure.fonte import baixar, ler_base, ler_ipca


@pytest.mark.live
def test_versao_fixada_baixa_com_o_hash_certo(tmp_path):
    baixar(tmp_path)
    base = ler_base(tmp_path)
    assert len(base) == 22_686
    assert set(base["edicao"]) >= {"2021", "2025-2026"}
    assert "2025-11" in ler_ipca(tmp_path)
