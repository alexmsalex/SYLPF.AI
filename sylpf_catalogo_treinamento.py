"""Shim de compatibilidade — o catálogo canônico vive em ``rede_neural/``."""

from rede_neural.sylpf_catalogo_treinamento import (  # noqa: F401
    obter_exemplos,
    obter_exemplos_em_lotes,
    resumo_catalogo,
)

__all__ = ["obter_exemplos", "obter_exemplos_em_lotes", "resumo_catalogo"]
