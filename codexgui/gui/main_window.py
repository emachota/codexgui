from __future__ import annotations

from PySide6.QtCore import QObject, QSize, QThread, Qt, Signal, Slot
from PySide6.QtWidgets import QMainWindow, QSplitter

from codexgui.backend.codex_process import CodexProcess
from codexgui.gui.chat_widget import ChatWidget
from codexgui.gui.file_explorer import FileExplorerWidget
from codexgui.gui.project_manager import ProjectManager
from codexgui.gui.styles import load_stylesheet


class CodexWorker(QObject):
    finished = Signal(str)

    def __init__(self, prompt: str, codex: CodexProcess) -> None:
        super().__init__()
        self.prompt = prompt
        self.codex = codex

    @Slot()
    def run(self) -> None:
        self.finished.emit(self.codex.ask(self.prompt))


class CodexGuiWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.codex = CodexProcess()
        self.thread: QThread | None = None
        self.worker: CodexWorker | None = None

        self.setWindowTitle("CodexGUI 0.2 - OpenAI Codex")
        self.resize(1200, 760)
        self.setMinimumSize(QSize(900, 560))
        self.setStyleSheet(load_stylesheet())

        self.file_explorer = FileExplorerWidget()
        self.chat = ChatWidget()
        self.project_manager = ProjectManager(self.codex)

        self._build_ui()
        self._connect_signals()
        self.file_explorer.set_project_path(str(self.project_manager.project_path))
        self.chat.append_system_message("Pronto. Envie uma pergunta para executar o Codex CLI.")
        self.chat.append_system_message(
            f"Workspace ativo: `{self.project_manager.project_path}`. "
            "As chamadas usam `codex exec -C caminho`."
        )

    def _build_ui(self) -> None:
        splitter = QSplitter(Qt.Horizontal)
        splitter.setObjectName("mainSplitter")
        splitter.addWidget(self.file_explorer)
        splitter.addWidget(self.chat)
        splitter.setSizes([320, 880])
        splitter.setCollapsible(0, False)
        splitter.setCollapsible(1, False)
        self.setCentralWidget(splitter)

    def _connect_signals(self) -> None:
        self.file_explorer.new_chat_requested.connect(self.new_chat)
        self.file_explorer.open_project_requested.connect(self.open_project)
        self.project_manager.project_changed.connect(self._handle_project_changed)
        self.chat.send_requested.connect(self.send_prompt)
        self.chat.stop_requested.connect(self.stop_codex)
        self.chat.apply_code_requested.connect(self.apply_code_change)

    @Slot()
    def new_chat(self) -> None:
        self.chat.clear_messages()
        self.chat.append_system_message("Novo chat iniciado.")
        self.chat.append_system_message(f"Workspace ativo: `{self.project_manager.project_path}`.")

    @Slot()
    def open_project(self) -> None:
        self.project_manager.choose_workspace(self)

    @Slot(str)
    def _handle_project_changed(self, path: str) -> None:
        self.file_explorer.set_project_path(path)
        self.chat.append_system_message(f"Workspace alterado para `{path}`.")

    @Slot(str)
    def send_prompt(self, prompt: str) -> None:
        if self.thread is not None:
            return

        self.chat.append_user_message(prompt)
        self.file_explorer.add_history_item(prompt)
        self.chat.clear_prompt()
        self.chat.set_waiting(True)
        self.chat.append_system_message(f"Executando `codex exec -C {self.project_manager.project_path}`...")

        self.thread = QThread(self)
        self.worker = CodexWorker(prompt, self.codex)
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(self._handle_codex_response)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self._cleanup_worker)
        self.thread.start()

    @Slot()
    def stop_codex(self) -> None:
        if self.thread is None:
            return
        self.chat.stop_button.setEnabled(False)
        self.codex.stop()

    @Slot(str)
    def apply_code_change(self, code: str) -> None:
        result = self.project_manager.apply_code_change(code)
        self.chat.append_system_message(result)

    @Slot(str)
    def _handle_codex_response(self, response: str) -> None:
        text = response.strip() or "O Codex não retornou conteúdo."
        self.chat.append_assistant_message(text)
        self.chat.set_waiting(False)

    @Slot()
    def _cleanup_worker(self) -> None:
        if self.thread is not None:
            self.thread.deleteLater()
        self.thread = None
        self.worker = None
