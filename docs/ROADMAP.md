# Roadmap do CodexGUI

Este documento valida e organiza a evolucao do CodexGUI a partir do estado atual do projeto.

## Estado atual

O projeto ja saiu de uma v0.1 simples. A base atual contem:

- backend com `CodexProcess`, usando `codex exec` e suporte a `-C` quando ha workspace ativo;
- janela principal com `QSplitter`;
- painel lateral com `QFileSystemModel` e `QTreeView`;
- chat com mensagens individuais, Markdown basico e blocos de codigo;
- botao para copiar codigo;
- tentativa de aplicar blocos `diff`/`patch` com `git apply`;
- cartao visual para aprovacao de comando, ainda sem integracao real ao fluxo do Codex CLI.

Por isso, o proximo passo nao deve ser apenas adicionar mais botoes na janela principal. O foco deve ser consolidar a arquitetura para que as proximas versoes crescam sem transformar `main_window.py` e `chat_widget.py` em arquivos grandes demais.

## Arquitetura alvo

```text
codexgui/
  backend/
    codex_process.py
    workspace.py
    history.py
    settings.py
    models.py
    approvals.py

  gui/
    widgets/
      chat_widget.py
      file_tree.py
      message_widget.py
      markdown_view.py
      terminal_widget.py

    dialogs/
      open_workspace.py
      settings_dialog.py

    main_window.py
    styles.py

resources/
docs/
main.py
```

### Ajustes sobre a proposta original

- `ProjectManager` deve migrar para `backend/workspace.py`, porque workspace e aplicacao de patch sao regras de projeto, nao widgets.
- `file_explorer.py` deve virar `gui/widgets/file_tree.py` ou `workspace_sidebar.py`, dependendo se ele continuar contendo historico e botoes.
- `chat_widget.py` deve ser dividido antes de crescer mais: `message_widget.py`, `markdown_view.py` e componentes de codigo.
- `settings.py` deve entrar antes de novas telas, pois ultimo workspace, caminho do Codex CLI, modelo, sandbox e politica de aprovacao precisam persistir.
- A aprovacao de comandos deve usar eventos estruturados do CLI quando possivel. O `codex exec --json` existe e deve ser investigado antes de qualquer parsing de texto.

## v0.2 - Workspace solido

Objetivo: transformar o chat em uma interface de trabalho por projeto.

Escopo:

- consolidar `backend/workspace.py`;
- mover a persistencia de ultimo workspace para `backend/settings.py`;
- manter o painel lateral com `QTreeView` e `QFileSystemModel`;
- garantir que toda chamada use `codex exec -C /caminho/do/projeto`;
- exibir o workspace ativo de forma clara;
- atualizar README e estrutura documentada;
- criar testes unitarios simples para logica sem Qt, principalmente workspace/settings.

Resultado esperado:

- abrir o app restaura o ultimo workspace valido;
- trocar workspace atualiza arvore, contexto do Codex e mensagens do chat;
- a janela principal coordena componentes, mas nao concentra regras de workspace.

## v0.3 - Chat moderno

Objetivo: aproximar a experiencia visual de uma interface moderna de assistente.

Escopo:

- separar widgets de mensagem em arquivo proprio;
- separar renderizacao Markdown em `markdown_view.py`;
- melhorar blocos de codigo com linguagem, copiar e aplicar patch;
- adicionar destaque de sintaxe via `QSyntaxHighlighter`;
- melhorar estados de carregamento, erro e resposta vazia;
- preservar historico visual da conversa durante a sessao.

Resultado esperado:

- cada mensagem e um widget independente;
- blocos de codigo ficam reutilizaveis;
- o chat deixa de depender de um unico `QTextEdit` ou de uma classe monolitica.

## v0.4 - Agente com aprovacao segura

Objetivo: permitir que o usuario controle comandos antes da execucao quando o Codex solicitar aprovacao.

Escopo:

- trocar a integracao simples por leitura de eventos com `codex exec --json`;
- mapear eventos do CLI para modelos internos em `backend/models.py`;
- representar pedidos de aprovacao em `backend/approvals.py`;
- exibir cartao com comando, diretorio e motivo quando disponivel;
- oferecer acoes: Permitir, Negar e Editar comando;
- configurar `--ask-for-approval` e `--sandbox` nas chamadas do Codex.

Risco tecnico:

- se o modo `exec --json` nao permitir responder interativamente a aprovacoes no mesmo processo, sera necessario usar outra superficie do Codex CLI, como app-server, exec-server, MCP server ou uma sessao interativa controlada por `QProcess`.

Resultado esperado:

- a GUI nao executa comandos destrutivos de forma opaca;
- o usuario ve o comando antes da execucao;
- a implementacao depende de eventos estruturados, nao de parsing fragil de texto.

## v0.5 - IDE assistida por IA

Objetivo: evoluir de GUI de chat para ambiente de desenvolvimento.

Escopo:

- abas inferiores com `QTabWidget`: Chat, Arquivos, Terminal, Git e Problemas;
- terminal integrado;
- visualizacao basica de Git;
- diff lado a lado;
- fluxo melhor para aplicar alteracoes;
- painel de problemas ou logs de execucao.

Resultado esperado:

- o CodexGUI passa a funcionar como uma IDE leve para projetos assistidos por IA;
- o usuario consegue conversar, inspecionar arquivos, aplicar diffs e acompanhar comandos sem sair da aplicacao.

## v1.0 - Ambiente completo

Objetivo: deixar de ser apenas uma interface grafica para `codex exec` e virar um ambiente de desenvolvimento assistido por IA.

Funcionalidades candidatas:

- interface inspirada no Codex para Windows;
- multiplos workspaces;
- historico de conversas por projeto;
- sessoes persistentes;
- Markdown robusto;
- blocos de codigo com destaque de sintaxe;
- execucao segura com confirmacao;
- terminal integrado;
- gerenciador visual de Git;
- visualizacao e aplicacao de diffs;
- configuracao de modelos, perfis, sandbox e politica de aprovacao;
- pacote `.deb` para ARM64.

## Recursos Qt recomendados

- `QTreeView`: explorador de arquivos;
- `QFileSystemModel`: arvore do projeto;
- `QSplitter`: layout tipo IDE;
- `QDockWidget`: paineis destacaveis no futuro;
- `QTabWidget`: abas inferiores;
- `QSyntaxHighlighter`: realce de codigo;
- `QTextBrowser`: Markdown basico;
- `QProcess`: comunicacao assincrona com Codex CLI;
- `QSettings`: persistencia de configuracoes locais.

## Ordem recomendada imediata

1. Atualizar documentacao do estado atual.
2. Criar `backend/settings.py` e persistir ultimo workspace.
3. Migrar `ProjectManager` para `backend/workspace.py`.
4. Dividir `chat_widget.py` em widgets menores.
5. Investigar `codex exec --json` com prompts que acionem leitura, escrita e comandos.
6. So depois implementar aprovacao real de comandos.
