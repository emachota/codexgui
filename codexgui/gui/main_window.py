from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QDir, QEvent, QObject, QSize, QThread, QTimer, Qt, Signal, Slot
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFileDialog,
    QFileSystemModel,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMainWindow,
    QPushButton,
    QPlainTextEdit,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QTextBrowser,
    QTreeView,
    QVBoxLayout,
    QWidget,
)

from codexgui.backend.codex_process import CodexProcess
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


class MessageCard(QFrame):
    def __init__(self, sender: str, text: str, role: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("messageCard")
        self.setProperty("role", role)
        self.setMaximumWidth(760)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)

        sender_label = QLabel(sender)
        sender_label.setObjectName("messageSender")
        sender_label.setProperty("role", role)

        self.body = QTextBrowser()
        self.body.setObjectName("messageBody")
        self.body.setOpenExternalLinks(True)
        self.body.setFrameShape(QFrame.NoFrame)
        self.body.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.body.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.body.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        self.body.document().setDefaultStyleSheet(
            """
            body { color: #e6edf3; font-family: "Segoe UI", sans-serif; }
            pre { background: #0d1117; border: 1px solid #30363d; border-radius: 6px; padding: 10px; }
            code { font-family: "Cascadia Mono", "Consolas", "DejaVu Sans Mono", monospace; color: #f0f6fc; }
            p { margin: 0 0 10px 0; }
            """
        )
        self.body.setMarkdown(text)
        self.body.document().documentLayout().documentSizeChanged.connect(self._sync_height)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
        layout.addWidget(sender_label)
        layout.addWidget(self.body)

        self._sync_height()

    def resizeEvent(self, event) -> None:  # type: ignore[override]
        super().resizeEvent(event)
        self._sync_height()

    def _sync_height(self, *_args) -> None:
        width = max(260, self.width() - 34)
        self.body.document().setTextWidth(width)
        height = int(self.body.document().size().height()) + 8
        self.body.setFixedHeight(max(34, height))


class CodexGuiWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.codex = CodexProcess()
        self.thread: QThread | None = None
        self.worker: CodexWorker | None = None
        self.project_root = Path.cwd()

        self.setWindowTitle("CodexGUI - OpenAI Codex")
        self.resize(1200, 760)
        self.setMinimumSize(QSize(900, 560))
        self.setStyleSheet(load_stylesheet())

        self._build_ui()
        self._load_project(self.project_root)
        self._append_system_message("Pronto. Envie uma pergunta para executar o Codex CLI.")

    def _build_ui(self) -> None:
        splitter = QSplitter(Qt.Horizontal)
        splitter.setObjectName("mainSplitter")
        splitter.addWidget(self._build_sidebar())
        splitter.addWidget(self._build_chat_panel())
        splitter.setSizes([300, 900])
        splitter.setCollapsible(0, False)
        splitter.setCollapsible(1, False)
        self.setCentralWidget(splitter)

    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")

        title = QLabel("CodexGUI")
        title.setObjectName("appTitle")

        self.new_chat_button = QPushButton("Novo Chat")
        self.new_chat_button.setObjectName("sidebarButton")
        self.new_chat_button.clicked.connect(self.new_chat)

        self.open_project_button = QPushButton("Abrir Projeto")
        self.open_project_button.setObjectName("sidebarButton")
        self.open_project_button.clicked.connect(self.open_project)

        files_label = QLabel("Arquivos do projeto")
        files_label.setObjectName("sectionLabel")

        self.file_model = QFileSystemModel(self)
        self.file_model.setFilter(QDir.AllDirs | QDir.Files | QDir.NoDotAndDotDot)
        self.file_tree = QTreeView()
        self.file_tree.setObjectName("fileTree")
        self.file_tree.setModel(self.file_model)
        self.file_tree.setHeaderHidden(True)
        self.file_tree.setAnimated(True)
        self.file_tree.setIndentation(14)

        history_label = QLabel("Histórico")
        history_label.setObjectName("sectionLabel")

        self.history_list = QListWidget()
        self.history_list.setObjectName("historyList")

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(16, 16, 14, 16)
        layout.setSpacing(10)
        layout.addWidget(title)
        layout.addWidget(self.new_chat_button)
        layout.addWidget(self.open_project_button)
        layout.addWidget(files_label)
        layout.addWidget(self.file_tree, 3)
        layout.addWidget(history_label)
        layout.addWidget(self.history_list, 2)
        return sidebar

    def _build_chat_panel(self) -> QWidget:
        panel = QWidget()
        panel.setObjectName("chatPanel")

        self.messages_host = QWidget()
        self.messages_host.setObjectName("messagesHost")
        self.messages_layout = QVBoxLayout(self.messages_host)
        self.messages_layout.setContentsMargins(22, 22, 22, 22)
        self.messages_layout.setSpacing(14)
        self.messages_layout.addStretch(1)

        self.scroll_area = QScrollArea()
        self.scroll_area.setObjectName("conversationView")
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setWidget(self.messages_host)

        self.prompt_input = QPlainTextEdit()
        self.prompt_input.setObjectName("promptInput")
        self.prompt_input.setPlaceholderText("Digite sua mensagem para o Codex...")
        self.prompt_input.setFixedHeight(108)
        self.prompt_input.installEventFilter(self)

        mono = QFont("Segoe UI")
        mono.setPointSize(10)
        self.prompt_input.setFont(mono)

        self.send_button = QPushButton("Enviar")
        self.send_button.setObjectName("sendButton")
        self.send_button.clicked.connect(self.send_prompt)

        self.stop_button = QPushButton("Parar")
        self.stop_button.setObjectName("stopButton")
        self.stop_button.setEnabled(False)
        self.stop_button.clicked.connect(self.stop_codex)

        buttons = QVBoxLayout()
        buttons.setSpacing(8)
        buttons.addWidget(self.send_button)
        buttons.addWidget(self.stop_button)
        buttons.addStretch(1)

        footer = QFrame()
        footer.setObjectName("composer")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(16, 14, 16, 14)
        footer_layout.setSpacing(12)
        footer_layout.addWidget(self.prompt_input, 1)
        footer_layout.addLayout(buttons)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.scroll_area, 1)
        layout.addWidget(footer)
        return panel

    @Slot()
    def new_chat(self) -> None:
        while self.messages_layout.count() > 1:
            item = self.messages_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self._append_system_message("Novo chat iniciado.")

    @Slot()
    def open_project(self) -> None:
        directory = QFileDialog.getExistingDirectory(self, "Abrir Projeto", str(self.project_root))
        if directory:
            self._load_project(Path(directory))

    def _load_project(self, path: Path) -> None:
        self.project_root = path
        root_index = self.file_model.setRootPath(str(path))
        self.file_tree.setRootIndex(root_index)
        for column in range(1, self.file_model.columnCount()):
            self.file_tree.hideColumn(column)

    @Slot()
    def send_prompt(self) -> None:
        prompt = self.prompt_input.toPlainText().strip()
        if not prompt or self.thread is not None:
            return

        self._append_user_message(prompt)
        self.history_list.insertItem(0, prompt.splitlines()[0][:80])
        self.prompt_input.clear()
        self._set_waiting(True)
        self._append_system_message("Executando `codex exec`...")

        self.thread = QThread(self)
        self.worker = CodexWorker(prompt, self.codex)
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(self._handle_codex_response)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self._cleanup_worker)
        self.thread.start()

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if watched is self.prompt_input and event.type() == QEvent.KeyPress:
            if event.key() in (Qt.Key_Return, Qt.Key_Enter) and event.modifiers() == Qt.NoModifier:
                self.send_prompt()
                return True
        return super().eventFilter(watched, event)

    @Slot()
    def stop_codex(self) -> None:
        if self.thread is None:
            return
        self.stop_button.setEnabled(False)
        self.codex.stop()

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
        self.stop_button.setEnabled(waiting)
        self.send_button.setText("Aguarde" if waiting else "Enviar")
        if not waiting:
            self.prompt_input.setFocus()

    def _append_user_message(self, text: str) -> None:
        self._append_message("Você", text, "user", Qt.AlignRight)

    def _append_assistant_message(self, text: str) -> None:
        self._append_message("Codex", text, "assistant", Qt.AlignLeft)

    def _append_system_message(self, text: str) -> None:
        self._append_message("CodexGUI", text, "assistant", Qt.AlignLeft)

    def _append_message(self, sender: str, text: str, role: str, alignment: Qt.AlignmentFlag) -> None:
        card = MessageCard(sender, text, role)
        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(0)

        if alignment == Qt.AlignRight:
            row_layout.addStretch(1)
            row_layout.addWidget(card)
        else:
            row_layout.addWidget(card)
            row_layout.addStretch(1)

        insert_at = max(0, self.messages_layout.count() - 1)
        self.messages_layout.insertWidget(insert_at, row)
        QTimer.singleShot(
            0,
            lambda: self.scroll_area.verticalScrollBar().setValue(
                self.scroll_area.verticalScrollBar().maximum()
            ),
        )
