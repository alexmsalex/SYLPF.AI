# Diagnóstico do projeto SYLPF — 2026-12-18

**Ambiente inspecionado:** Windows, branch `master`, venv `.venv` (Python 3.14.6); Python do sistema 3.14.7.
**Escopo:** leitura de código, importações, testes em subprocesso, `git status` e artefatos. **Nenhum arquivo de código foi modificado.**

## 1. O que é o projeto

Assistente pessoal local em português (**Sylpf**, avatar de elfa) com:

- API local em `127.0.0.1:8000` (`sylpf_server.py`, `http.server` padrão) com interface web embutida e SSE streaming;
- motor em `rede_neural/sylpf.ai.py` (shim de compatibilidade em `sylpf.ai.py` na raiz);
- classificador de intenções em PyTorch (`rede_neural/neural.py`, `model.py`), arquitetura cognitiva L0–L6, consciência artificial, princípios morais, aprendizado avançado e arquitetura orgânica;
- modelo auxiliar opcional Ollama/OpenAI; componentes nativos .NET em `native/` (Audio, Effects, Video, Vision);
- instalador/desinstalador PowerShell/BAT (`instalador_sylpf.ps1`, `Instalar_SYLPF.bat`, `Desinstalar_SYLPF.ps1`);
- memória criptografada por DPAPI no Windows (`config.json` é o bloco `SYLPF-DPAPI-1`, não editar manualmente).

## 2. Saúde verificada

| Verificação | Resultado |
|---|---|
| Compilação Python (77 arquivos `.py` varridos) | **0 erros de sintaxe** |
| Imports centrais (`main`, `rede_neural`, `model`, `neural`, `sylpf_arquitetura_cognitiva`, `arquitetura_organica`, `Sentiment_inference`) | OK no venv |
| `tests/test_arquitetura_cognitiva.py` | **13/13 OK** |
| `tests/test_sentiment_inference.py` | **12/12 OK** |
| `tests/test_sylpf_server.py` | **BLOQUEADO** — `ModuleNotFoundError: rede_neural.sylpf_web` |
| `tests/test_sylpf_gui_avatar.py` | **BLOQUEADO** — falta `Pillow` |
| `tests/test_rede_neural.py`, `test_avatar_visual.py`, `test_sylpf_ai.py` | **Sem conclusão** — encerramento abrupto do interpretador, sem traceback |
| Porta 8000 no momento da inspeção | livre; servidor não foi iniciado (evitar gravação de memória sem solicitação) |
| Git | 477 arquivos rastreados; **87 entradas não commitadas**: 47 modificados, 36 não rastreados, 3 excluídos, 2 `AM`, 1 staged |

## 3. Problemas priorizados

### P1 — Bloqueiam execução ou testes

1. **Servidor web não carrega.** `sylpf_server.py:27` importa `sylpf_web.PAGINA`; `sylpf_web.py:13` faz `from rede_neural.sylpf_web import PAGINA`, mas `rede_neural/sylpf_web.py` **não existe** — só existe `rede_neural/sylpf_web.html` (23,6 KB). No commit `HEAD`, `sylpf_web.py` trazia a página HTML inline; a refatoração quebrou o ponto de partida da API.
   - Correção possível (a): `git checkout HEAD -- sylpf_web.py` (restaura a página inline).
   - Correção possível (b): criar `rede_neural/sylpf_web.py` expondo `PAGINA` lendo `rede_neural/sylpf_web.html`, e confirmar que o HTML é a versão atual da interface.
2. **Falta `pytest` no venv e no Python do sistema** (`No module named pytest`). Os `.pyc` indicam execução prévia com pytest 9.1.1 em outro ambiente. A suíte não roda com `python -m pytest` aqui.
3. **Dependências do lock ausentes no venv:** `openai==3.61.0` e `pillow==12.3.0` (`requirements-sylpf.lock`). Sem Pillow, `tests/test_sylpf_gui_avatar.py` não importa; `sylpf_gui.py` usa fallback, mas os frames do avatar ficam indisponíveis.
4. **Três módulos de teste encerram o interpretador sem gravar resultado:** `test_rede_neural`, `test_avatar_visual`, `test_sylpf_ai`. Hipóteses: conflito nativo torch 2.15 + TensorFlow 2.22 no mesmo processo, Tkinter em sessão sem área de desktop interativa, ou falha em DLL nativa. Precisa de reprodução interativa com saída completa.
5. **Modelo auxiliar inconsistente:** `Modelfile` usa `llama3.2`; `sylpf_config.json` usa `qwen2.5:7b`; `LEIA-ME-INSTALACAO.md` cita `qwen2.5:1.5b` como padrão. Definir uma única fonte de verdade.

### P2 — Organização, risco e consistência

6. **Dois bancos de memória divergentes:** `dados/memorias/` (servidor, via `sylpf_paths.diretorio_dados()`) e `sylpf_dados/memorias/` (motor padrão em `main.py`). Mesmos nomes de arquivos, tamanhos diferentes (ex.: `sylpf_rede_intencoes.json` 3.827.608 vs 3.824.376 bytes; `sylpf_treino_qwen.json` diferente). Risco de estado dividido conforme o ponto de entrada.
7. **Git mistura código, artefatos e dados pessoais:**
   - `blobs/` ≈ **6,7 GB** em 28 arquivos, não rastreado; não deveria entrar no repositório.
   - 54 arquivos de build nativos rastreados sob `native/**/obj|bin`; há também `bin/` e `obj/Release/` não rastreados.
   - Memórias pessoais em `dados/memorias/*.json` e `sylpf_dados/memorias/*.json` ainda não rastreadas, mas o `.gitignore` atual **não os protege** — commit acidental pode vazar dados.
   - `.gitignore` cobre apenas `__pycache__/`, `*.pyc`, `.pytest_cache/`, `dist/`, `*.blend1`, `node_modules/`.
8. **Refatoração em andamento não commitada:** `treino.py`, `vocabulario.py` e `rede_neural/_FRASES_CARINHO.py` foram removidos; novos módulos em `rede_neural/` (`continuo.py`, `evolucional.py`, `idiomas.py`, `modulo_afetivo.py`, `sylpf.ai.py`, `sylpf_catalogo_treinamento.py`, `sylpf_defcom.py`, `sylpf_pesquisa_web.py`, `sylph.py`, `treino.py`, `treino_qwen.py`, `vocabulario.py`) ainda não rastreados. Vale um commit de consolidação após os testes ficarem verdes.
9. **Legado Tk na raiz sem destino definido:** `app.py` (31 KB), `interface.py` (44 KB), `avatar.py` e `Avatar Elfa v1.1.py` (~20 KB cada, conteúdo diferente), `PersonagemVirtual.py`, `avatar_visual.py` (38 KB), `appchat.py`, `automacao.py`, `ficha.py`, `_gerar.py`, `generate.py`, `migracoe.py`, `caminhos.py`. Sugestão: mover o que não é ponto de entrada para `rede_neural/legado/` e manter apenas os módulos ativos.
10. **Lixo e binários avulsos na raiz:** `nul` (0 B), `neural` (0 B), `repair.exe` (5,25 MB), `agent_infra.dll` (10,9 MB), `mcp_helper.dll` (16,8 MB), `aha_net.dll` (2,0 MB), `jazz.dll` (1,4 MB), `aha_vod_upload_wrapper.dll` (1,0 MB), `lark_settings` (2,16 MB), arquivo com emoji no nome (178 KB), `gui.out/err` e `gui_smoke.out/err`, `First Run` (8 B).
11. **venv com distribuição quebrada:** pastas `~ip` e `~ip-26.1.2.dist-info` em `site-packages`; o pip emite `Ignoring invalid distribution ~ip`.
12. **Dependências opcionais sem declaração coerente:** `requirements.txt` pede `playsound==1.2.2` (ausente; usado por módulos Tk legados); `requirements-sylpf-media.txt` lista apenas `pythonnet>=3.0,<4` (ausente), apesar do nome "mídia".

### P3 — Qualidade menor

13. `sylpf_linux_media.py:130`: `SyntaxWarning` de `return` dentro de bloco `finally`.
14. Opcionais ausentes com warnings degradantes (não bloqueiam): scikit-learn, pandas, deap, optuna, sounddevice, opencv (`cv2`), trimesh, matplotlib.
15. Dois arquivos vazios com staging: `rede_neural/legado/amor_materno.py` e `rede_neural/pricipios_morais.py` (0 bytes) — revisar se são placeholders.
16. `config.json` é protegido por DPAPI; substituir por JSON plano quebraria a carga — registrar para futuras edições.

## 4. Plano sugerido, em ordem

1. Corrigir `sylpf_web.py` (P1.1) e validar `.venv\Scripts\python.exe sylpf_server.py` + `GET /health`.
2. Instalar as travas e o runner no venv: `pip install -r requirements-sylpf.lock pytest`; rodar `.venv\Scripts\python.exe -m pytest -q`.
3. Reproduzir localmente os três módulos que encerram o interpretador e registrar o traceback completo; separar pesos torch/TensorFlow quando o módulo não precisar dos dois.
4. Unificar o diretório de memória (padrão único ou `SYLPF_DATA_DIR`) e migrar a pasta legada sem sobrescrever memória existente.
5. Ampliar `.gitignore` (dados pessoais, `blobs/`, `native/**/bin|obj`, logs `gui.*`, `.idea/`) e remover do rastreamento os artefatos de build com `git rm --cached`.
6. Commits por tema após os testes verdes: (a) consolidação da refatoração `rede_neural/`; (b) correções do servidor; (c) limpeza de legado e lixo.
7. Decidir o destino dos arquivos Tk legados e dos binários avulsos antes de remover qualquer um.

## 5. Comandos úteis

```powershell
# Teste básico (sem pytest)
.venv\Scripts\python.exe -m unittest discover -s tests

# Subir a API local (escutado só em 127.0.0.1:8000)
.venv\Scripts\python.exe sylpf_server.py

# Diagnóstico do ambiente/motor
python sylph.py doctor

# Estado do repositório
git status --short
git diff --stat
```

## 6. Limites desta inspeção

- O ambiente Windows oscilou offline durante a coleta; três módulos de teste não terminaram e não há diagnóstico de causa raiz dos encerramentos.
- O servidor não foi iniciado para não gravar memória antes da solicitação do usuário.
- Projetos .NET em `native/` não foram compilados (SDK .NET não verificado nesta máquina); não há Dockerfile; hardware (câmera, microfone, porta serial) e benchmark 1080p não foram testados.
- A inspeção foi exclusivamente estática e de teste em subprocesso; não houve alteração de código.
