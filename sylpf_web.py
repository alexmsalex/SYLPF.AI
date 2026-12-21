"""Shim de compatibilidade — implementação real em ``rede_neural``.

O instalador (``instalador_sylpf.ps1``) e o empacotador
(``montar_programa.py``) exigem ``sylpf_web.py`` na raiz do programa, e
``sylpf_server.py`` o importa como módulo de topo para obter ``PAGINA``.
A lógica vive em ``rede_neural/sylpf_web.py``; este arquivo apenas
reexporta a API para não duplicar código.
"""

try:  # importado como parte do pacote (ex.: testes com pacote raiz)
    from .rede_neural.sylpf_web import PAGINA  # noqa: F401
except ImportError:  # importado como módulo de topo (cwd no sys.path)
    from rede_neural.sylpf_web import PAGINA  # noqa: F401
