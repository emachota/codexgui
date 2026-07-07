# CodexGUI

Interface desktop em português brasileiro para usar o OpenAI Codex CLI.

## Recursos

- Janela gráfica com PySide6.
- Tema escuro.
- Área de conversa com mensagens individuais.
- Renderização básica de Markdown.
- Blocos de código com botão de copiar.
- Aplicação de blocos `diff`/`patch` no workspace ativo.
- Painel lateral com árvore de arquivos do projeto.
- Seleção de workspace.
- Campo de entrada e botão Enviar.
- Integração com o comando `/home/orangepi/.local/bin/codex exec -C caminho "pergunta"`.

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
docs/
  ROADMAP.md
codexgui/
  backend/
    codex_process.py
  gui/
    chat_widget.py
    file_explorer.py
    main_window.py
    project_manager.py
    styles.py
```

## Roadmap

O planejamento validado para as próximas versões está em [docs/ROADMAP.md](docs/ROADMAP.md).

Resumo:

- v0.2: consolidar workspace, settings e estrutura interna.
- v0.3: separar widgets do chat e melhorar Markdown/código.
- v0.4: integrar aprovações seguras usando eventos estruturados do Codex CLI.
- v0.5: adicionar abas, terminal, Git e diff.
- v1.0: evoluir para uma IDE leve assistida por IA.

## Observações

A versão atual executa uma pergunta por vez. Enquanto o Codex está processando, o campo de entrada e o botão Enviar ficam desativados.

A aprovação visual de comandos existe como componente de interface, mas ainda precisa ser conectada a um fluxo real do Codex CLI. A investigação recomendada é usar `codex exec --json` antes de implementar parsing de saída textual.
