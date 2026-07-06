# CodexGUI

Interface desktop em português brasileiro para usar o OpenAI Codex CLI.

## Recursos

- Janela gráfica com PySide6.
- Tema escuro.
- Área de conversa no estilo ChatGPT.
- Campo de entrada e botão Enviar.
- Integração com o comando `/home/orangepi/.local/bin/codex exec "pergunta"`.

## Ambiente

- Debian 12 ARM64
- Python 3.11
- PySide6
- Codex CLI instalado em `/home/orangepi/.local/bin/codex`

## Instalação

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Execução

```bash
python main.py
```

## Estrutura

```text
main.py
requirements.txt
README.md
codexgui/
  backend/
    codex_process.py
  gui/
    main_window.py
    styles.py
```

## Observações

A primeira versão executa uma pergunta por vez. Enquanto o Codex está processando, o campo de entrada e o botão Enviar ficam desativados.
