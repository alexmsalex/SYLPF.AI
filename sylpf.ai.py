"""Shim de compatibilidade — motor real em ``rede_neural/sylpf.ai.py``.

O servidor (``sylpf_server.py``), ``ia_sylpf.py`` e os testes carregam
este arquivo por caminho (``spec_from_file_location``/``SourceFileLoader``);
o instalador e o empacotador também o esperam na raiz. A implementação
vive em ``rede_neural/sylpf.ai.py``; este arquivo apenas a carrega e
reexporta seus símbolos.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_NOME_MOTOR = "sylpf_ai_motor"
_PATH = Path(__file__).resolve().parent / "rede_neural" / "sylpf.ai.py"

_mod = sys.modules.get(_NOME_MOTOR)
if _mod is None:
    _spec = importlib.util.spec_from_file_location(_NOME_MOTOR, _PATH)
    if _spec is None or _spec.loader is None:
        raise RuntimeError("Não foi possível carregar o motor da Sylpf.")
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules[_NOME_MOTOR] = _mod
    _spec.loader.exec_module(_mod)

InteligenciaSylpf = _mod.InteligenciaSylpf
EstadoAfetivo = _mod.EstadoAfetivo
Episodio = _mod.Episodio
SEP = _mod.SEP
_FRASES_CARINHO = _mod._FRASES_CARINHO
_gerar_modelo_qwen = _mod._gerar_modelo_qwen
_gerar_modelo_openai = _mod._gerar_modelo_openai
_normalizar_texto = _mod.InteligenciaSylpf._normalizar_texto

__all__ = [
    "InteligenciaSylpf",
    "EstadoAfetivo",
    "Episodio",
    "SEP",
]

if __name__ == "__main__":
    _mod.main()
