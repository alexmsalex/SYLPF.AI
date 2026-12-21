"""Shim de compatibilidade — implementação real em ``rede_neural``.

``sylph.bat`` executa ``python sylph.py`` na raiz do programa (ex.:
``sylph.py doctor``). A lógica vive em ``rede_neural/sylph.py``; este
arquivo delega a execução mantendo o comportamento de script.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Garante que a raiz do programa esteja no sys.path para resolver
# ``rede_neural`` quando o arquivo é executado diretamente.
_RAIZ = str(Path(__file__).resolve().parent)
if _RAIZ not in sys.path:
    sys.path.insert(0, _RAIZ)

from rede_neural.sylph import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
