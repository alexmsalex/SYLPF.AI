# 🧝 SYLPF.AI — Assistente Virtual Elfa

> Um assistente de inteligência artificial com avatar virtual, feito para ser seu companheiro pessoal no computador!

## 📌 Sobre o Projeto

O **SYLPF.AI** é um assistente virtual desenvolvido em Python, com uma personagem elfa como avatar. Ele foi criado para interagir com o usuário através de conversas, automação de tarefas, pesquisa na web e muito mais.

Diferente de assistentes genéricos, o SYLPF tem um visual próprio e uma personalidade, trazendo uma experiência mais imersiva e carinhosa.

### ✨ Principais Funcionalidades

- 🗨️ **Chat com IA**: conversas naturais com o assistente
- 🧝 **Avatar Virtual**: personagem elfa 2D/3D que aparece na tela
- 🌐 **Pesquisa na Web**: busca informações diretamente pela interface
- ⚙️ **Automação**: execução de tarefas automatizadas no sistema
- 🎨 **Personalização**: configurações do avatar e da interface
- 📝 **Sistema de Logs e Diagnóstico**: para acompanhar o funcionamento

## 💻 Requisitos

### Sistema Operacional
- ✅ **Windows** (principalmente, pois há scripts `.bat` e `.ps1`)
- ⚠️ Linux (suporte parcial via `sylpf_linux_media.py`)

### Linguagem
- **Python 3.x**

### Bibliotecas e Dependências
```
tkinter
pyttsx3
speechrecognition
pyaudio
requests
json
```

## 📥 Instalação

### Método 1 — Instalador Automático
1. Baixe todos os arquivos do repositório
2. Execute o arquivo:
```
Instalar_SYLPF.bat
```
3. Aguarde a instalação terminar

### Método 2 — Manual
1. Clone o repositório:
```bash
git clone https://github.com/alexmsalex/SYLPF.AI.git
```
2. Entre na pasta:
```bash
cd SYLPF.AI
```
3. Instale as dependências:
```bash
pip install -r requirements.txt
```
4. Execute o programa:
```bash
python main.py
```

## ▶️ Como Usar

1. **Iniciar o SYLPF**
   - Dê dois cliques em `Iniciar_SYLPF_Desktop.bat`
   - Ou execute `python main.py` pelo terminal

2. **Tela Principal**
   - O avatar da elfa aparece na tela
   - Você pode digitar mensagens na caixa de chat
   - O assistente responde e o avatar reage

3. **Configurações**
   - Abra o arquivo `avatar_config.json` para mudar características da personagem
   - O arquivo `sylpf_config.json` controla as configurações gerais da IA

4. **Desinstalar**
   - Execute `Desinstalar_SYLPF.bat`

## 📸 Capturas de Tela

> *(Em breve! Adicione suas imagens aqui)*

```
![Tela Principal do SYLPF.AI](caminho/para/imagem.png)
```

## 📁 Estrutura dos Arquivos Principais

| Arquivo | Função |
|---------|--------|
| `main.py` | Arquivo principal de execução |
| `ia_sylpf.py` | Lógica da inteligência artificial |
| `avatar.py` | Sistema do avatar virtual |
| `avatar_visual.py` | Renderização visual da personagem |
| `sylpf_gui.py` | Interface gráfica |
| `automacao.py` | Sistema de automação de tarefas |
| `sylpf_pesquisa_web.py` | Pesquisas na internet |
| `avatar_config.json` | Configurações do avatar |
| `config.json` | Configurações gerais |

## 🛠️ Em Desenvolvimento

- 🎤 Reconhecimento de voz
- 🔊 Voz mais natural para o avatar
- 🎬 Animações mais fluidas da elfa
- 🔌 Sistema de plugins
- 💾 Banco de dados para salvar conversas

## 👨‍💻 Desenvolvedor

**Alex Miranda Sales** — [alexmsalex](https://github.com/alexmsalex)

## 📄 Licença

*(Adicione sua licença aqui)*
```

---

## 📋 Próximos passos que você pode fazer:

1. **Criar o `requirements.txt`** com todas as bibliotecas
2. **Tirar as capturas de tela** do seu programa e adicionar no README
3. **Criar uma pasta `assets/`** para guardar as imagens do avatar
4. **Adicionar uma licença** (MIT é uma boa escolha para projetos open-source!)

Quer que eu também crie o **`requirements.txt`** para você? 😊
