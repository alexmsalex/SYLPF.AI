"""Interface desktop da Sylpf em estilo pastel NariYume (Tkinter).

Visual inspirado no app NariYume: paleta rosa/creme quente, botões em
formato de pílula, bolhas de mensagem arredondadas, avatar em cartão
claro e barra de entrada arredondada. Toda a lógica do motor, do Qwen e
do avatar foi preservada em relação à interface anterior.
"""

from __future__ import annotations

import importlib.util
import json
import math
import os
import sys
import threading
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import messagebox, ttk

import tkinter.font as tkfont

from sylpf_paths import diretorio_dados

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None
    ImageTk = None


# ============================================================
#  ⚙️  CONFIGURAÇÃO DO QWEN 2.5
#  Mantida em UM único lugar para facilitar a troca.
#  Prioridade de resolução (ver carregar_config_qwen):
#    1. Variáveis de ambiente QWEN_API_KEY / QWEN_BASE_URL / QWEN_MODEL
#    2. Arquivo qwen_config.json ({"api_key":"...","base_url":"...","modelo":"..."})
#    3. Constantes abaixo
#
#  Ollama local (padrão):
#    base_url = "http://localhost:11434/v1"
#    modelo   = "qwen2.5:7b"       (chat) ou "qwen2.5-coder:7b" (código)
#    api_key  = ""                  (Ollama ignora)
#
#  DashScope (nuvem Alibaba):
#    base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
#    modelo   = "qwen2.5-72b-instruct" (ou 7b/14b/32b-instruct)
#    api_key  = "sk-..."            (sua chave DashScope)
# ============================================================

QWEN_API_KEY = ""
QWEN_BASE_URL = "http://localhost:11434/v1"
MODELO_QWEN = "qwen2.5:7b"

BASE_DIR = Path(__file__).resolve().parent
ENGINE_FILE = BASE_DIR / "sylpf.ai.py"
AVATAR_FILE = BASE_DIR / "avatar" / "sylpf_avatar.jpeg"
AVATAR_3D_ANIMATION = BASE_DIR / "avatar" / "animacoes" / "sylpf_avatar_3d.gif"
QWEN_CONFIG_FILE = BASE_DIR / "qwen_config.json"
AVATAR_PATH_SIZE = (320, 430)
AVATAR_ANIMATION_INTERVAL_MS = 75

# ============================================================
#  🎨 PALETA NARIYUME — rosa pastel, creme quente e bege
# ============================================================

CORES = {
    # Fundo geral e painéis
    "fundo": "#FBE9F0",            # rosa bebê de fundo
    "fundo_chat": "#FFF5F1",       # creme quente da área de conversa
    "lateral": "#FCEFF4",          # painel lateral rosado
    "cartao": "#FFFFFF",
    "cartao_claro": "#FCE3EC",
    # Bordas e acentos
    "borda": "#F3CFDB",
    "borda_acento": "#E79FBD",
    # Textos
    "titulo": "#C95F86",           # rosa roseiro
    "texto": "#5C4150",            # marrom-plumáceo suave
    "muted": "#A08390",
    "muted_claro": "#B79AA6",
    # Estados
    "sucesso": "#5FA887",
    "aviso": "#C99A4E",
    "erro": "#D96C7F",
    "usuario": "#C95F86",
    "sylpf": "#C95F86",
    "sistema": "#B79AA6",
    # Bolhas
    "bolha_sylpf": "#FFFFFF",
    "bolha_usuario": "#F9D8E5",
    "bolha_sombra": "#F7D6E2",
}

PLACEHOLDER_ENTRADA = "Fale com a Sylpf..."


# ============================================================
#  Componentes visuais estilo NariYume
# ============================================================

def _arredondar_retangulo(canvas: tk.Canvas, x1: int, y1: int,
                          x2: int, y2: int, raio: float,
                          preencher: str, contorno: str, largura: int = 1) -> None:
    """Desenha um retângulo com cantos arredondados no Canvas."""
    raio = min(raio, (x2 - x1) / 2, (y2 - y1) / 2)
    pontos = [
        x1 + raio, y1, x2 - raio, y1, x2, y1, x2, y1 + raio,
        x2, y2 - raio, x2, y2, x2 - raio, y2, x1 + raio, y2,
        x1, y2, x1, y2 - raio, x1, y1 + raio, x1, y1,
        ]
    canvas.create_polygon(
        pontos, smooth=True, fill=preencher, outline=contorno, width=largura
    )


class BotaoPilula(tk.Canvas):
    """Botão arredondado (pill) com estados hover e desabilitado."""

    def __init__(self, pai, texto: str, comando=None, primario: bool = False,
                 altura: int = 38, state: str = "normal"):
        super().__init__(pai, height=altura, highlightthickness=0, bd=0,
                         bg=pai.cget("bg"))
        self._fonte = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        self._texto = texto
        self._comando = comando
        self.primario = primario
        self._estado = state
        self._hover = False
        self._largura_texto = max(86, self._fonte.measure(texto) + 38)
        self.configure(width=self._largura_texto)
        self.bind("<Button-1>", self._ao_clicar)
        self.bind("<Enter>", self._ao_entrar)
        self.bind("<Leave>", self._ao_sair)
        self.bind("<Configure>", lambda _e: self._desenhar())

    def _cores(self):
        if self._estado == "disabled":
            return "#F2E5EA", "#E6CDD7", "#BBA7B1"
        if self.primario:
            if self._hover:
                return "#E883A8", "#E883A8", "#FFFFFF"
            return "#D96B93", "#D96B93", "#FFFFFF"
        if self._hover:
            return "#FBE0EA", "#E79FBD", "#B35A7D"
        return "#FFFFFF", "#EFC3D4", "#B35A7D"

    def _desenhar(self) -> None:
        self.delete("all")
        largura = self.winfo_width() or self._largura_texto
        altura = int(self["height"])
        preencher, contorno, frente = self._cores()
        _arredondar_retangulo(
            self, 2, 2, largura - 2, altura - 2, altura / 2,
            preencher, contorno, 1
        )
        self.create_text(
            largura / 2, altura / 2, text=self._texto,
            fill=frente, font=self._fonte
        )

    def _ao_clicar(self, _evento) -> None:
        if self._estado != "disabled" and self._comando:
            self._comando()

    def _ao_entrar(self, _evento) -> None:
        self._hover = True
        self._desenhar()

    def _ao_sair(self, _evento) -> None:
        self._hover = False
        self._desenhar()

    def configure(self, **kw) -> None:  # noqa: D401 - mantém a API do antigo botão
        if "state" in kw:
            self._estado = kw.pop("state")
            self._desenhar()
        if "text" in kw:
            self._texto = kw.pop("text")
            self._largura_texto = max(86, self._fonte.measure(self._texto) + 38)
            super().configure(width=self._largura_texto)
            self._desenhar()
        if kw:
            super().configure(**kw)


# ============================================================
#  Utilidades de configuração do motor
# ============================================================

def carregar_config_qwen() -> tuple[str, str, str]:
    """Resolve (api_key, base_url, modelo) do Qwen nesta ordem:
    1. Variáveis de ambiente QWEN_API_KEY / QWEN_BASE_URL / QWEN_MODEL
    2. Arquivo local qwen_config.json
    3. Constantes QWEN_API_KEY / QWEN_BASE_URL / MODELO_QWEN
    """
    api_key = os.environ.get("QWEN_API_KEY", "").strip()
    base_url = os.environ.get("QWEN_BASE_URL", "").strip()
    modelo = os.environ.get("QWEN_MODEL", "").strip()

    if QWEN_CONFIG_FILE.exists():
        try:
            dados = json.loads(QWEN_CONFIG_FILE.read_text(encoding="utf-8"))
            if not api_key:
                api_key = str(dados.get("api_key", "")).strip()
            if not base_url:
                base_url = str(dados.get("base_url", "")).strip()
            if not modelo:
                modelo = str(dados.get("modelo", "")).strip()
        except Exception:
            pass

    return (
        api_key or QWEN_API_KEY.strip(),
        base_url or QWEN_BASE_URL.strip(),
        modelo or MODELO_QWEN.strip(),
    )


def _criar_frames_avatar(imagem, quantidade: int = 24):
    if quantidade < 1:
        raise ValueError("A quantidade de quadros deve ser positiva.")
    if Image is None:
        raise RuntimeError("Pillow é necessário para animar o avatar.")

    largura, altura = imagem.size
    cor_fundo = imagem.getpixel((0, 0))
    frames = []

    for indice in range(quantidade):
        fase = 2 * math.pi * indice / quantidade
        escala_horizontal = 0.90 + 0.10 * (0.5 + 0.5 * math.cos(fase))
        largura_frame = max(1, round(largura * escala_horizontal))
        avatar = imagem.resize(
            (largura_frame, altura),
            Image.Resampling.LANCZOS,
        )
        quadro = Image.new(imagem.mode, (largura, altura), cor_fundo)
        deslocamento_y = round(3 * math.sin(2 * fase))
        quadro.paste(
            avatar,
            ((largura - largura_frame) // 2, deslocamento_y),
        )
        frames.append(
            quadro.rotate(
                3.5 * math.sin(fase),
                resample=Image.Resampling.BICUBIC,
                expand=False,
                fillcolor=cor_fundo,
                )
        )

    return frames


def carregar_motor():
    spec = importlib.util.spec_from_file_location("sylpf_ai", ENGINE_FILE)
    if spec is None or spec.loader is None:
        raise RuntimeError("Não foi possível carregar o motor da Sylpf.")
    modulo = importlib.util.module_from_spec(spec)
    sys.modules["sylpf_ai"] = modulo
    spec.loader.exec_module(modulo)
    return modulo.InteligenciaSylpf(
        diretorio=str(diretorio_dados()),
        diretorio_recursos=str(BASE_DIR),
    )


# ============================================================
#  Aplicação principal
# ============================================================

class AplicacaoSylpf:
    def __init__(self, raiz: tk.Tk) -> None:
        # Propaga a configuração Qwen para o motor via variável de ambiente
        api_key, base_url, modelo = carregar_config_qwen()
        if api_key:
            os.environ["QWEN_API_KEY"] = api_key
        os.environ["QWEN_BASE_URL"] = base_url
        os.environ["QWEN_MODEL"] = modelo

        self.raiz = raiz
        self.raiz.title("SYLPF ✿ Presença Inteligente")
        self.raiz.geometry("1120x800")
        self.raiz.minsize(960, 720)
        self.raiz.configure(bg=CORES["fundo"])

        self.motor = None
        self.avatar_tk = None
        self.avatar_frames = []
        self.avatar_animation_index = 0
        self.processando = False

        self._fonte_bolha = tkfont.Font(family="Segoe UI", size=10)

        self._configurar_estilos()
        self._montar_interface()

        threading.Thread(target=self._iniciar_motor, daemon=True).start()

    # --------------------------------------------------------
    #  Estilos ttk
    # --------------------------------------------------------

    def _configurar_estilos(self) -> None:
        estilo = ttk.Style(self.raiz)
        estilo.theme_use("clam")

        # Campo de entrada em estilo NariYume
        estilo.configure(
            "Rosa.TEntry",
            fieldbackground=CORES["cartao"],
            foreground=CORES["texto"],
            insertcolor=CORES["titulo"],
            bordercolor=CORES["borda_acento"],
            darkcolor=CORES["cartao"],
            lightcolor=CORES["cartao"],
            borderwidth=1,
            relief="flat",
            padding=(14, 10),
        )
        estilo.map(
            "Rosa.TEntry",
            bordercolor=[("focus", CORES["titulo"])],
            fieldbackground=[("focus", "#FFFBFD")],
        )

        # Scrollbar clara e rosada
        estilo.configure(
            "Vertical.TScrollbar",
            background=CORES["cartao_claro"],
            troughcolor=CORES["fundo_chat"],
            bordercolor=CORES["fundo_chat"],
            arrowcolor=CORES["muted"],
            darkcolor=CORES["cartao_claro"],
            lightcolor=CORES["cartao_claro"],
            relief="flat",
            width=10,
        )
        estilo.map(
            "Vertical.TScrollbar",
            background=[("active", CORES["borda_acento"])],
        )

    # --------------------------------------------------------
    #  Construção da interface
    # --------------------------------------------------------

    def _montar_interface(self) -> None:
        # Barra superior no estilo do app: placa do personagem + ações
        barra_topo = tk.Frame(self.raiz, bg=CORES["fundo"], height=64)
        barra_topo.pack(fill="x")
        barra_topo.pack_propagate(False)

        placa = tk.Label(
            barra_topo,
            text="✿  Sylpf",
            bg=CORES["cartao"],
            fg=CORES["titulo"],
            font=("Segoe UI", 14, "bold"),
            padx=18, pady=8,
            highlightbackground=CORES["borda_acento"],
            highlightthickness=1,
        )
        placa.pack(side="left", padx=(18, 10), pady=12)

        tk.Label(
            barra_topo,
            text="companheira digital · dados salvos só neste computador",
            bg=CORES["fundo"],
            fg=CORES["muted"],
            font=("Segoe UI", 9),
        ).pack(side="left", pady=12)

        botoes_topo = tk.Frame(barra_topo, bg=CORES["fundo"])
        botoes_topo.pack(side="right", padx=16)
        BotaoPilula(
            botoes_topo, "Configurar Qwen",
            comando=self.abrir_configuracao_qwen,
        ).pack(side="left", padx=(0, 10), pady=12)
        BotaoPilula(
            botoes_topo, "Encerrar sessão",
            comando=self.encerrar_sessao,
        ).pack(side="left", pady=12)

        # Corpo: lateral + conversa
        painel_principal = tk.Frame(self.raiz, bg=CORES["fundo"])
        painel_principal.pack(fill="both", expand=True)

        lateral = tk.Frame(
            painel_principal,
            bg=CORES["lateral"],
            width=350,
            highlightbackground=CORES["borda"],
            highlightthickness=1,
        )
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)
        self._montar_lateral(lateral)

        area_conversa = tk.Frame(
            painel_principal,
            bg=CORES["fundo_chat"],
            highlightbackground=CORES["borda"],
            highlightthickness=1,
        )
        area_conversa.pack(side="right", fill="both", expand=True)
        self._montar_area_conversa(area_conversa)

    # ---- Painel lateral: avatar, status e diagnósticos ----

    def _montar_lateral(self, lateral: tk.Frame) -> None:
        tk.Label(
            lateral,
            text="✦ SYLPF",
            bg=CORES["lateral"],
            fg=CORES["titulo"],
            font=("Segoe UI", 22, "bold"),
        ).pack(pady=(20, 0))
        tk.Label(
            lateral,
            text="C O M P A N H E I R A   D I G I T A L",
            bg=CORES["lateral"],
            fg=CORES["muted"],
            font=("Segoe UI", 8, "bold"),
        ).pack(pady=(2, 0))

        # Placa de nome, igual a "Nari ✿ Yume" do app
        placa_nome = tk.Label(
            lateral,
            text="Sylpf ✿",
            bg=CORES["cartao"],
            fg=CORES["titulo"],
            font=("Segoe UI", 15, "bold"),
            padx=20, pady=6,
            highlightbackground=CORES["borda_acento"],
            highlightthickness=1,
        )
        placa_nome.pack(pady=(14, 8))

        # Cartão do avatar
        cartao_avatar = tk.Frame(
            lateral,
            bg=CORES["cartao"],
            highlightbackground=CORES["borda_acento"],
            highlightthickness=1,
        )
        cartao_avatar.pack(fill="x", padx=18, pady=(6, 8))

        self.avatar_label = tk.Label(
            cartao_avatar,
            bg=CORES["cartao"],
            text="Carregando avatar...",
            fg=CORES["titulo"],
        )
        self.avatar_label.pack(padx=16, pady=14)
        self._carregar_avatar()

        # Pílula de status
        self.status_pill = tk.Frame(
            lateral,
            bg=CORES["cartao"],
            highlightbackground=CORES["borda"],
            highlightthickness=1,
        )
        self.status_pill.pack(fill="x", padx=18, pady=(0, 4))

        self.status_label = tk.Label(
            self.status_pill,
            text="● Inicializando...",
            bg=CORES["cartao"],
            fg=CORES["aviso"],
            font=("Segoe UI", 10, "bold"),
            pady=8,
        )
        self.status_label.pack(fill="x")
        self._definir_pill_status("inicializando")

        # Cartão de diagnósticos
        cartao_status = tk.Frame(
            lateral,
            bg=CORES["cartao"],
            highlightbackground=CORES["borda"],
            highlightthickness=1,
        )
        cartao_status.pack(fill="x", padx=18, pady=(10, 0))

        tk.Label(
            cartao_status,
            text="✿ DIAGNÓSTICO",
            bg=CORES["cartao"],
            fg=CORES["muted"],
            font=("Segoe UI", 8, "bold"),
            anchor="w",
        ).pack(fill="x", padx=14, pady=(10, 4))

        self.modelo_label = self._rotulo_diagnostico(cartao_status, "Modelo: verificando")
        self.estado_label = self._rotulo_diagnostico(cartao_status, "Estado: neutro")
        self.aprendizado_label = self._rotulo_diagnostico(cartao_status, "MLP: verificando")
        self.consciencia_label = self._rotulo_diagnostico(cartao_status, "Consciência: verificando")
        self.modelos_label = self._rotulo_diagnostico(cartao_status, "Modelos: verificando")
        self.effects_label = self._rotulo_diagnostico(cartao_status, "Effects: verificando")

        tk.Frame(lateral, bg=CORES["lateral"], height=14).pack(fill="x", padx=18)

    def _rotulo_diagnostico(self, pai: tk.Frame, texto: str) -> tk.Label:
        rotulo = tk.Label(
            pai,
            text=texto,
            bg=CORES["cartao"],
            fg=CORES["muted_claro"],
            font=("Segoe UI", 9),
            anchor="w",
            padx=14,
            pady=3,
        )
        rotulo.pack(fill="x")
        return rotulo

    # ---- Área de conversa com bolhas arredondadas ----------

    def _montar_area_conversa(self, area: tk.Frame) -> None:
        # Cabeçalho discreto
        cabecalho = tk.Frame(area, bg=CORES["fundo_chat"], height=64)
        cabecalho.pack(fill="x")
        cabecalho.pack_propagate(False)

        titulo_coluna = tk.Frame(cabecalho, bg=CORES["fundo_chat"])
        titulo_coluna.pack(side="left", padx=24, pady=12)

        tk.Label(
            titulo_coluna,
            text="Conversa privada",
            bg=CORES["fundo_chat"],
            fg=CORES["texto"],
            font=("Segoe UI", 15, "bold"),
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            titulo_coluna,
            text="Suas mensagens ficam apenas neste computador",
            bg=CORES["fundo_chat"],
            fg=CORES["muted"],
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(fill="x")

        # Corpo: canvas rolável com bolhas
        corpo = tk.Frame(area, bg=CORES["fundo_chat"])
        corpo.pack(fill="both", expand=True, padx=18, pady=(4, 10))

        cartao_chat = tk.Frame(
            corpo,
            bg=CORES["fundo_chat"],
            highlightbackground=CORES["borda"],
            highlightthickness=1,
        )
        cartao_chat.pack(fill="both", expand=True)

        self._canal = tk.Canvas(
            cartao_chat,
            bg=CORES["fundo_chat"],
            highlightthickness=0,
            bd=0,
        )
        barra = ttk.Scrollbar(
            cartao_chat, orient="vertical", command=self._canal.yview
        )
        self._canal.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self._canal.pack(side="left", fill="both", expand=True)

        self._quadro = tk.Frame(self._canal, bg=CORES["fundo_chat"])
        self._janela_mensagens = self._canal.create_window(
            (0, 0), window=self._quadro, anchor="nw"
        )
        self._quadro.bind(
            "<Configure>",
            lambda _e: self._canal.configure(
                scrollregion=self._canal.bbox("all")
            ),
        )
        self._canal.bind(
            "<Configure>",
            lambda e: self._canal.itemconfigure(
                self._janela_mensagens, width=e.width
            ),
        )
        self._ligar_rolagem(self._canal)
        self._ligar_rolagem(self._quadro)

        # Área de entrada estilo NariYume (pílula branca + botão rosa)
        entrada = tk.Frame(area, bg=CORES["fundo_chat"])
        entrada.pack(fill="x", padx=18, pady=(0, 10))

        cartao_entrada = tk.Frame(
            entrada,
            bg=CORES["cartao"],
            highlightbackground=CORES["borda_acento"],
            highlightthickness=1,
        )
        cartao_entrada.pack(side="left", fill="x", expand=True)

        tk.Label(
            cartao_entrada,
            text="♡",
            bg=CORES["cartao"],
            fg=CORES["borda_acento"],
            font=("Segoe UI", 13),
        ).pack(side="left", padx=(12, 0))

        self.campo = ttk.Entry(
            cartao_entrada,
            style="Rosa.TEntry",
            font=("Segoe UI", 11),
        )
        self.campo.pack(side="left", fill="x", expand=True, ipady=8)
        self.campo.insert(0, PLACEHOLDER_ENTRADA)
        self.campo.configure(foreground=CORES["muted"])
        self.campo.bind("<FocusIn>", self._ocultar_placeholder)
        self.campo.bind("<FocusOut>", self._mostrar_placeholder)
        self.campo.bind("<Return>", lambda _evento: self.enviar())

        self.botao_enviar = BotaoPilula(
            entrada, "➤ Enviar", comando=self.enviar, primario=True,
        )
        self.botao_enviar.pack(side="left", padx=(10, 0), ipady=2)
        self.botao_enviar.configure(state="disabled")

        # Atalhos inferiores, equivalentes às abas Figurinhas / Foto / Ligar
        atalhos = tk.Frame(area, bg=CORES["fundo_chat"])
        atalhos.pack(fill="x", padx=18, pady=(0, 14))

        BotaoPilula(
            atalhos, "✿ Aprender (/ensinar)",
            comando=lambda: self._inserir_comando("/ensinar "),
            altura=32,
        ).pack(side="left", padx=(0, 10))
        BotaoPilula(
            atalhos, "🔍 Pesquisar (/pesquisar)",
            comando=lambda: self._inserir_comando("/pesquisar "),
            altura=32,
        ).pack(side="left", padx=(0, 10))
        BotaoPilula(
            atalhos, "🧹 Limpar conversa",
            comando=self._limpar_conversa,
            altura=32,
        ).pack(side="left")

        self._adicionar_mensagem(
            "sylpf",
            "Olá. Estou pronta para conversar com você.",
        )

    # ---- Rolagem do canvas ---------------------------------

    def _ligar_rolagem(self, widget: tk.Widget) -> None:
        def rolar(evento):
            if hasattr(evento, "num") and evento.num == 5:
                self._canal.yview_scroll(1, "units")
            elif hasattr(evento, "num") and evento.num == 4:
                self._canal.yview_scroll(-1, "units")
            else:
                self._canal.yview_scroll(int(-getattr(evento, "delta", 0) / 120), "units")

        widget.bind("<Enter>", lambda _e: widget.bind_all("<MouseWheel>", rolar))
        widget.bind("<Leave>", lambda _e: widget.unbind_all("<MouseWheel>"))
        widget.bind("<Button-4>", lambda _e: self._canal.yview_scroll(-1, "units"))
        widget.bind("<Button-5>", lambda _e: self._canal.yview_scroll(1, "units"))

    # ---- Pílula de status ----------------------------------

    _PILL_CORES = {
        "inicializando": ("#FBEFD8", CORES["aviso"]),
        "pensando": ("#FBE0EA", CORES["titulo"]),
        "pronto": ("#DFF0E7", CORES["sucesso"]),
        "erro": ("#FBE3E8", CORES["erro"]),
    }

    def _definir_pill_status(self, estado: str) -> None:
        fundo, cor = self._PILL_CORES.get(estado, self._PILL_CORES["inicializando"])
        self.status_pill.configure(bg=fundo)
        self.status_label.configure(bg=fundo, fg=cor)

    # ---- Placeholder do campo de entrada --------------------

    def _ocultar_placeholder(self, _evento=None) -> None:
        if self.campo.get() == PLACEHOLDER_ENTRADA:
            self.campo.delete(0, "end")
            self.campo.configure(foreground=CORES["texto"])

    def _mostrar_placeholder(self, _evento=None) -> None:
        if not self.campo.get().strip():
            self.campo.insert(0, PLACEHOLDER_ENTRADA)
            self.campo.configure(foreground=CORES["muted"])

    def _atualizar_placeholder(self) -> None:
        if not self.campo.get().strip():
            self.campo.insert(0, PLACEHOLDER_ENTRADA)
            self.campo.configure(foreground=CORES["muted"])

    def _inserir_comando(self, prefixo: str) -> None:
        self.campo.delete(0, "end")
        self.campo.insert(0, prefixo)
        self.campo.configure(foreground=CORES["texto"])
        self.campo.focus_set()

    def _limpar_conversa(self) -> None:
        for filho in self._quadro.winfo_children():
            filho.destroy()

    # ---- Avatar ---------------------------------------------

    def _carregar_avatar(self) -> None:
        if not AVATAR_3D_ANIMATION.exists() and not AVATAR_FILE.exists():
            return
        try:
            if Image is not None and ImageTk is not None:
                largura, altura = AVATAR_PATH_SIZE
                if AVATAR_3D_ANIMATION.exists():
                    with Image.open(AVATAR_3D_ANIMATION) as animacao:
                        for indice in range(animacao.n_frames):
                            animacao.seek(indice)
                            quadro = animacao.convert("RGBA")
                            quadro.thumbnail(
                                (largura, altura),
                                Image.Resampling.LANCZOS,
                            )
                            self.avatar_frames.append(
                                ImageTk.PhotoImage(quadro.copy())
                            )
                else:
                    imagem = Image.open(AVATAR_FILE).convert("RGB")
                    imagem.thumbnail((largura, altura), Image.Resampling.LANCZOS)
                    self.avatar_frames = [
                        ImageTk.PhotoImage(frame)
                        for frame in _criar_frames_avatar(imagem)
                    ]
                if not self.avatar_frames:
                    raise RuntimeError("A animação 3D não contém quadros.")
                self.avatar_tk = self.avatar_frames[0]
                self.avatar_label.configure(image=self.avatar_tk, text="")
                self._animar_avatar()
            else:
                self.avatar_tk = tk.PhotoImage(file=str(AVATAR_FILE))
                self.avatar_label.configure(image=self.avatar_tk, text="")
        except Exception as erro:
            self.avatar_label.configure(
                text=f"Avatar indisponível\n{erro}",
                fg=CORES["erro"],
            )

    def _animar_avatar(self) -> None:
        if not self.avatar_frames:
            return
        self.avatar_animation_index = (
                                              self.avatar_animation_index + 1
                                      ) % len(self.avatar_frames)
        self.avatar_tk = self.avatar_frames[self.avatar_animation_index]
        self.avatar_label.configure(image=self.avatar_tk)
        self.raiz.after(AVATAR_ANIMATION_INTERVAL_MS, self._animar_avatar)

    # ---- Bolhas de mensagem ---------------------------------

    def _quebrar_texto(self, texto: str, largura_max: int) -> list[str]:
        linhas: list[str] = []
        for paragrafo in texto.split("\n"):
            palavras = paragrafo.split()
            atual = ""
            for palavra in palavras:
                teste = (atual + " " + palavra).strip()
                if self._fonte_bolha.measure(teste) <= largura_max:
                    atual = teste
                else:
                    if atual:
                        linhas.append(atual)
                    atual = palavra
            linhas.append(atual)
        return linhas

    def _criar_bolha(self, coluna: tk.Frame, texto: str, lado: str,
                     fundo: str, contorno: str, cor_texto: str) -> tk.Canvas:
        largura_interna = 392
        linhas = self._quebrar_texto(texto, largura_interna - 28)
        maior = max(
            (self._fonte_bolha.measure(linha) for linha in linhas if linha),
            default=80,
        )
        largura = min(largura_interna, maior + 30)
        altura = len(linhas) * self._fonte_bolha.metrics("linespace") + 22

        bolha = tk.Canvas(
            coluna, width=largura, height=altura,
            bg=CORES["fundo_chat"], highlightthickness=0, bd=0,
        )
        _arredondar_retangulo(
            bolha, 1, 1, largura - 1, altura - 1, 14,
            fundo, contorno, 1
        )
        bolha.create_text(
            15, 11, anchor="nw",
            text="\n".join(linhas),
            font=self._fonte_bolha, fill=cor_texto,
            width=largura - 30,
        )
        return bolha

    def _mensagem_sistema(self, texto: str, erro: bool = False) -> None:
        rotulo = tk.Label(
            self._quadro,
            text=texto,
            bg=CORES["fundo_chat"],
            fg=CORES["erro"] if erro else CORES["sistema"],
            font=("Segoe UI", 9, "italic"),
            wraplength=430,
            justify="center",
        )
        rotulo.pack(pady=(6, 2), anchor="center")
        self._rolar_para_fim()

    def _adicionar_mensagem(self, remetente: str, texto: str) -> None:
        if remetente == "usuario":
            lado = "direita"
            nome, nome_cor = "Você ♡", CORES["usuario"]
            fundo, contorno = CORES["bolha_usuario"], CORES["borda_acento"]
            cor_texto = CORES["texto"]
        elif remetente == "sylpf":
            lado = "esquerda"
            nome, nome_cor = "Sylpf ✿", CORES["sylpf"]
            fundo, contorno = CORES["bolha_sylpf"], CORES["borda"]
            cor_texto = CORES["texto"]
        else:
            self._mensagem_sistema(texto, erro=(remetente == "erro"))
            return

        linha = tk.Frame(self._quadro, bg=CORES["fundo_chat"])
        linha.pack(fill="x", pady=(8, 2),
                   anchor="w" if lado == "esquerda" else "e")
        coluna = tk.Frame(linha, bg=CORES["fundo_chat"])
        coluna.pack(anchor="w" if lado == "esquerda" else "e")

        tk.Label(
            coluna,
            text=nome,
            bg=CORES["fundo_chat"],
            fg=nome_cor,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w" if lado == "esquerda" else "e", padx=5, pady=(0, 2))

        bolha = self._criar_bolha(
            coluna, texto, lado, fundo, contorno, cor_texto
        )
        bolha.pack(anchor="w" if lado == "esquerda" else "e")
        self._rolar_para_fim()

    def _rolar_para_fim(self) -> None:
        self._canal.update_idletasks()
        self._canal.yview_moveto(1.0)

    # ---- Motor: inicialização e estados ---------------------

    def _iniciar_motor(self) -> None:
        try:
            self.motor = carregar_motor()
            modelo = self.motor.modelo_local
            self.raiz.after(0, lambda: self._definir_status(True, modelo))
            self.raiz.after(0, self._atualizar_estado)
        except Exception as erro:
            self.raiz.after(0, lambda: self._definir_status(False, str(erro)))

    def _definir_status(self, pronto: bool, detalhe: str) -> None:
        if pronto:
            self._definir_pill_status("pronto")
            self.status_label.configure(text="● Sylpf conectada")
            self.modelo_label.configure(text=f"Modelo: {detalhe}")
            self.botao_enviar.configure(state="normal")
            if self.motor.aprendizado_profundo is not None:
                status = self.motor.aprendizado_profundo.get_status()
                frameworks = status["frameworks_disponiveis"]
                framework = "PyTorch" if frameworks["pytorch"] else "indisponível"
                self.aprendizado_label.configure(
                    text=f"MLP: {framework} • {status['device']}"
                )
            if self.motor.consciencia is not None:
                status = self.motor.consciencia.get_status()
                self.consciencia_label.configure(
                    text=f"Consciência: {status['estado']} "
                         f"• {status['metricas']['nivel_consciencia']:.0%}"
                )
            if self.motor.integracao_modelos is not None:
                status = self.motor.integracao_modelos.get_status()
                self.modelos_label.configure(
                    text=f"Modelos: {status['modelos_encontrados']} "
                         f"• erros: {status['erros']}"
                )
            if self.motor.integracao_effects is not None:
                status = self.motor.integracao_effects.get_status()
                self.effects_label.configure(
                    text=f"Effects: {status['efeitos_encontrados']} "
                         f"• shaders: {status['shaders_encontrados']}"
                )
        else:
            self._definir_pill_status("erro")
            self.status_label.configure(text="● Erro ao iniciar")
            self.modelo_label.configure(text=str(detalhe))
            self.botao_enviar.configure(state="disabled")

    def _atualizar_estado(self) -> None:
        if self.motor is None:
            return
        estado = self.motor.sentir()
        valencia = estado["valencia"]
        afeicao = estado["afeicao"]
        if valencia > 0.25:
            humor = "alegre"
        elif valencia < -0.25:
            humor = "preocupada"
        elif afeicao > 0.65:
            humor = "carinhosa"
        else:
            humor = "serena"
        self.estado_label.configure(text=f"Estado: {humor}")
        if self.motor.consciencia is not None:
            status = self.motor.consciencia.get_status()
            self.consciencia_label.configure(
                text=f"Consciência: {status['estado']} "
                     f"• {status['metricas']['nivel_consciencia']:.0%}"
            )
        if self.motor.integracao_modelos is not None:
            status = self.motor.integracao_modelos.get_status()
            self.modelos_label.configure(
                text=f"Modelos: {status['modelos_encontrados']} "
                     f"• erros: {status['erros']}"
            )

    # ---- Envio e processamento de mensagens -----------------

    def enviar(self) -> None:
        if self.processando:
            return
        mensagem = self.campo.get().strip()
        if not mensagem or mensagem == PLACEHOLDER_ENTRADA:
            return
        if self.motor is None:
            messagebox.showwarning(
                "Sylpf",
                "A Sylpf ainda está inicializando.",
            )
            return

        comandos = mensagem.lower()
        if comandos in {"sair", "exit", "quit"}:
            self.encerrar_sessao()
            return

        self.campo.delete(0, "end")
        self._atualizar_placeholder()
        self._adicionar_mensagem("usuario", mensagem)
        self.processando = True
        self.botao_enviar.configure(state="disabled")
        self._definir_pill_status("pensando")
        self.status_label.configure(
            text="● Sylpf pensando...",
            fg=CORES["titulo"],
        )
        threading.Thread(
            target=self._processar_mensagem,
            args=(mensagem,),
            daemon=True,
        ).start()

    def _processar_mensagem(self, mensagem: str) -> None:
        try:
            if mensagem.lower().startswith("/ensinar "):
                instrucao = mensagem[len("/ensinar "):]
                pergunta, separador, resposta_ensinada = instrucao.partition("=>")
                if not separador:
                    raise ValueError(
                        "Formato: /ensinar pergunta => resposta que devo usar"
                    )
                self.motor.ensinar(pergunta.strip(), resposta_ensinada.strip())
                resposta = "Aprendi esse exemplo e o salvei na memória deste computador."
            elif mensagem.lower().startswith("/pesquisar "):
                consulta = mensagem[len("/pesquisar "):].strip()
                from sylpf_pesquisa_web import (
                    pesquisar,
                    texto_para_conhecimento,
                )

                resultados = pesquisar(consulta)
                if resultados:
                    texto_local = texto_para_conhecimento(resultados, consulta)
                    self.motor.aprender_conteudo_local(
                        texto_local, "pesquisa web", consulta
                    )
                    resposta = "Pesquisei e guardei os resultados localmente:\n" + "\n".join(
                        f"• {item['titulo']} — {item['url']}" for item in resultados
                    )
                else:
                    resposta = "Não encontrei resultados para essa pesquisa."
            else:
                resposta = self.motor.interagir(mensagem)
            self.raiz.after(
                0,
                lambda: self._concluir_mensagem(resposta),
            )
        except Exception as erro:
            texto = str(erro)
            self.raiz.after(
                0,
                lambda: self._concluir_mensagem(
                    f"Não consegui concluir a resposta: {texto}",
                    erro=True,
                ),
            )

    def _concluir_mensagem(self, resposta: str, erro: bool = False) -> None:
        self._adicionar_mensagem("erro" if erro else "sylpf", resposta)
        self.processando = False
        self.botao_enviar.configure(state="normal")
        if erro:
            self._definir_pill_status("erro")
            self.status_label.configure(text="● Erro na resposta")
        else:
            self._definir_pill_status("pronto")
            self.status_label.configure(text="● Sylpf conectada")
        self._atualizar_estado()
        self.campo.focus_set()

    # ---- Ações ----------------------------------------------

    def abrir_configuracao_qwen(self) -> None:
        """Mostra a configuração atual do Qwen e abre o link relevante."""
        api_key, base_url, modelo = carregar_config_qwen()
        local = "localhost" in base_url or "127.0.0.1" in base_url

        if local:
            webbrowser.open("https://ollama.com/library/qwen2.5")
            resumo = (
                f"Configuração atual: Ollama local ({base_url}), "
                f"modelo '{modelo}'. "
                f"Para trocar, edite '{QWEN_CONFIG_FILE.name}' ao lado da "
                "interface ou defina as variáveis QWEN_* no ambiente."
            )
        else:
            webbrowser.open("https://help.aliyun.com/zh/model-studio/get-api-key")
            resumo = (
                f"Configuração atual: DashScope ({base_url}), "
                f"modelo '{modelo}'. "
                f"Arquivo de configuração: '{QWEN_CONFIG_FILE}'."
            )

        # Propaga para esta sessão
        if api_key:
            os.environ["QWEN_API_KEY"] = api_key
        os.environ["QWEN_BASE_URL"] = base_url
        os.environ["QWEN_MODEL"] = modelo

        self._adicionar_mensagem("sylpf", resumo)

    def encerrar_sessao(self) -> None:
        if self.motor is not None:
            try:
                self.motor.encerrar_conversa()
            except Exception:
                pass
        self._adicionar_mensagem(
            "sylpf",
            "A sessão foi encerrada. Os dados preservados continuam disponíveis.",
        )
        self.campo.delete(0, "end")
        self._atualizar_placeholder()


def main() -> None:
    raiz = tk.Tk()
    AplicacaoSylpf(raiz)
    raiz.protocol("WM_DELETE_WINDOW", lambda: raiz.destroy())
    raiz.mainloop()


if __name__ == "__main__":
    main()