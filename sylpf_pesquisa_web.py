"""Shim de compatibilidade — implementação real em ``rede_neural``.

O instalador (``instalador_sylpf.ps1``) e o empacotador
(``montar_programa.py``) exigem ``sylpf_pesquisa_web.py`` na raiz do
programa, e ``sylpf_server.py``/``sylpf_gui.py`` o importam como módulo
de topo. A lógica vive em ``rede_neural/sylpf_pesquisa_web.py``; este
arquivo apenas reexporta a API para não duplicar código.
"""

try:  # importado como parte do pacote (ex.: testes com pacote raiz)
    from .rede_neural.sylpf_pesquisa_web import (  # noqa: F401
        ErroPesquisa,
        PesquisadorWeb,
        ResultadoBusca,
        pesquisar,
        resposta_amigavel,
        texto_para_conhecimento,
    )
except ImportError:  # importado como módulo de topo (cwd no sys.path)
    from rede_neural.sylpf_pesquisa_web import (  # noqa: F401
        ErroPesquisa,
        PesquisadorWeb,
        ResultadoBusca,
        pesquisar,
        resposta_amigavel,
        texto_para_conhecimento,
    )
