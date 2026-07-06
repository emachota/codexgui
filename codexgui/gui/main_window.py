from __future__ import annotations

from PySide6.QtCore import QObject, QThread, Qt, Signal, Slot
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from codexgui.backend.codex_process import CodexProcess
from codexgui.gui.styles import APP_STYLESHEET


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

        self.setWindowTitle("CodexGUI - OpenAI Codex")
        self.resize(960, 680)
        self.setStyleSheet(APP_STYLESHEET)

        self.conversation = QTextEdit()
        self.conversation.setObjectName("conversationView")
        self.conversation.setReadOnly(True)
        self.conversation.setAcceptRichText(False)

        title = QLabel("CodexGUI")
        title.setObjectName("titleLabel")
        title.setAlignment(Qt.AlignCenter)

        self.prompt_input = QLineEdit()
        self.prompt_input.setObjectName("promptInput")
        self.prompt_input.setPlaceholderText("Digite sua pergunta para o Codex...")
        self.prompt_input.returnPressed.connect(self.send_prompt)

        self.send_button = QPushButton("Enviar")
        self.send_button.setObjectName("sendButton")
        self.send_button.clicked.connect(self.send_prompt)

        input_layout = QHBoxLayout()
        input_layout.setSpacing(10)
        input_layout.addWidget(self.prompt_input, 1)
        input_layout.addWidget(self.send_button)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(18, 16, 18, 18)
        main_layout.setSpacing(12)
        main_layout.addWidget(title)
        main_layout.addWidget(self.conversation, 1)
        main_layout.addLayout(input_layout)

        central = QWidget()
        central.setLayout(main_layout)
        self.setCentralWidget(central)

        self._append_system_message("Pronto. Envie uma pergunta para executar o Codex CLI.")

    @Slot()
    def send_prompt(self) -> None:
        prompt = self.prompt_input.text().strip()
        if not prompt or self.thread is not None:
            return

        self._append_user_message(prompt)
        self.prompt_input.clear()
        self._set_waiting(True)
        self._append_system_message("Executando codex exec...")

        self.thread = QThread(self)
        self.worker = CodexWorker(prompt, self.codex)
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(self._handle_codex_response)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self._cleanup_worker)
        self.thread.start()

    @Slot(str)
    def _handle_codex_response(self, response: str) -> None:
        text = response.strip() or "O Codex não retornou conteúdo."
        self._append_assistant_message(text)
        self._set_waiting(False)

    @Slot()
    def _cleanup_worker(self) -> None:
        if self.thread is not None:
            self.thread.deleteLater()
        self.thread = None
        self.worker = None

    def _set_waiting(self, waiting: bool) -> None:
        self.prompt_input.setDisabled(waiting)
        self.send_button.setDisabled(waiting)
        if waiting:
            self.send_button.setText("Aguarde")
        else:
            self.send_button.setText("Enviar")
            self.prompt_input.setFocus()

    def _append_user_message(self, text: str) -> None:
        self._append_message("Você", text)

    def _append_assistant_message(self, text: str) -> None:
        self._append_message("Codex", text)

    def _append_system_message(self, text: str) -> None:
        self._append_message("CodexGUI", text)

    def _append_message(self, sender: str, text: str) -> None:
        self.conversation.append(f"{sender}:")
        self.conversation.append(text)
        self.conversation.append("")
