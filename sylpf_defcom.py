"""Shim de compatibilidade — implementação real em ``rede_neural``.

``sylpf_server.py`` importa ``from sylpf_defcom import ...`` como módulo
de topo e o instalador/empacotador esperam o arquivo na raiz. A lógica
vive em ``rede_neural/sylpf_defcom.py``; este arquivo apenas reexporta
a API para não duplicar código.
"""

try:  # importado como parte do pacote (ex.: testes com pacote raiz)
    from .rede_neural.sylpf_defcom import (  # noqa: F401
        FERRAMENTAS_DEFENSIVAS,
        verificar_defesas,
        verificar_portas_locais,
    )
except ImportError:  # importado como módulo de topo (cwd no sys.path)
    from rede_neural.sylpf_defcom import (  # noqa: F401
        FERRAMENTAS_DEFENSIVAS,
        verificar_defesas,
        verificar_portas_locais,
    )
