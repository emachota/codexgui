from __future__ import annotations

import re
from dataclasses import dataclass

from PySide6.QtCore import QEvent, QObject, QTimer, Qt, Signal, Slot
from PySide6.QtGui import QColor, QFont, QSyntaxHighlighter, QTextCharFormat
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)


FENCED_CODE_RE = re.compile(r"```([^\n`]*)\n(.*?)```", re.DOTALL)


class CodeHighlighter(QSyntaxHighlighter):
    def __init__(self, document, language: str = "") -> None:
        super().__init__(document)
        self.language = language.lower().strip()
        self.rules = self._build_rules()

    def _format(self, color: str, bold: bool = False) -> QTextCharFormat:
        text_format = QTextCharFormat()
        text_format.setForeground(QColor(color))
        if bold:
            text_format.setFontWeight(QFont.Bold)
        return text_format

    def _build_rules(self) -> list[tuple[re.Pattern[str], QTextCharFormat]]:
        comment_format = self._format("#8b949e")
        string_format = self._format("#a5d6ff")
        keyword_format = self._format("#ff7b72", True)
        number_format = self._format("#79c0ff")
        diff_add_format = self._format("#3fb950")
        diff_remove_format = self._format("#f85149")
        diff_meta_format = self._format("#d2a8ff", True)

        if self.language in {"diff", "patch"}:
            return [
                (re.compile(r"^\+.*"), diff_add_format),
                (re.compile(r"^-.*"), diff_remove_format),
                (re.compile(r"^(@@|diff --git|index |--- |\+\+\+ ).*"), diff_meta_format),
            ]

        keywords = (
            "and|as|assert|async|await|break|class|const|continue|def|elif|else|except|"
            "false|finally|for|from|function|if|import|in|let|none|null|or|pass|return|"
            "true|try|var|while|with|yield"
        )
        return [
            (re.compile(rf"\b({keywords})\b"), keyword_format),
            (re.compile(r"#[^\n]*|//[^\n]*"), comment_format),
            (re.compile(r"\"[^\"\\]*(?:\\.[^\"\\]*)*\"|'[^'\\]*(?:\\.[^'\\]*)*'"), string_format),
            (re.compile(r"\b\d+(?:\.\d+)?\b"), number_format),
        ]

    def highlightBlock(self, text: str) -> None:  # noqa: N802 - Qt override
        for pattern, text_format in self.rules:
            for match in pattern.finditer(text):
                self.setFormat(match.start(), match.end() - match.start(), text_format)


class AutoHeightMarkdown(QTextBrowser):
    def __init__(self, markdown: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("messageBody")
        self.setOpenExternalLinks(True)
        self.setFrameShape(QFrame.NoFrame)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        self.document().setDefaultStyleSheet(
            """
            body { color: #e6edf3; font-family: "Segoe UI", sans-serif; }
            code { font-family: "Cascadia Mono", "Consolas", "DejaVu Sans Mono", monospace; color: #f0f6fc; }
            p { margin: 0 0 10px 0; }
            ul, ol { margin-top: 0; }
            """
        )
        self.setMarkdown(markdown)
        self.document().documentLayout().documentSizeChanged.connect(self.sync_height)
        self.sync_height()

    def resizeEvent(self, event) -> None:  # type: ignore[override]
        super().resizeEvent(event)
        self.sync_height()

    def sync_height(self, *_args) -> None:
        width = max(260, self.width() - 8)
        self.document().setTextWidth(width)
        height = int(self.document().size().height()) + 8
        self.setFixedHeight(max(28, height))


class CodeBlockWidget(QFrame):
    copy_requested = Signal(str)
    apply_requested = Signal(str)

    def __init__(self, code: str, language: str = "", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.code = code.rstrip("\n")
        self.language = language.strip() or "texto"
        self.setObjectName("codeBlock")

        language_label = QLabel(self.language)
        language_label.setObjectName("codeLanguageLabel")

        copy_button = QPushButton("Copiar código")
        copy_button.setObjectName("codeActionButton")
        copy_button.clicked.connect(self._copy_code)

        apply_button = QPushButton("Aplicar alteração")
        apply_button.setObjectName("codeActionButton")
        apply_button.clicked.connect(lambda: self.apply_requested.emit(self.code))

        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(8)
        header.addWidget(language_label)
        header.addStretch(1)
        header.addWidget(copy_button)
        header.addWidget(apply_button)

        self.editor = QPlainTextEdit()
        self.editor.setObjectName("codeViewer")
        self.editor.setReadOnly(True)
        self.editor.setPlainText(self.code)
        self.editor.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.editor.setFont(QFont("Cascadia Mono", 10))
        self.highlighter = CodeHighlighter(self.editor.document(), self.language)
        self._sync_height()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)
        layout.addLayout(header)
        layout.addWidget(self.editor)

    def _copy_code(self) -> None:
        QApplication.clipboard().setText(self.code)
        self.copy_requested.emit(self.code)

    def _sync_height(self) -> None:
        line_count = max(1, self.code.count("\n") + 1)
        visible_lines = min(18, line_count)
        self.editor.setFixedHeight(visible_lines * 21 + 18)


class ApprovalCard(QFrame):
    allow_requested = Signal(str)
    deny_requested = Signal(str)

    def __init__(self, command: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.command = command.strip()
        self.setObjectName("approvalCard")
        self.setProperty("role", "approval")

        title = QLabel("Codex quer executar")
        title.setObjectName("approvalTitle")

        command_view = QPlainTextEdit()
        command_view.setObjectName("approvalCommand")
        command_view.setReadOnly(True)
        command_view.setLineWrapMode(QPlainTextEdit.NoWrap)
        command_view.setPlainText(self.command)
        command_view.setFont(QFont("Cascadia Mono", 10))
        command_view.setFixedHeight(54)

        allow_button = QPushButton("Permitir")
        allow_button.setObjectName("allowButton")
        allow_button.clicked.connect(lambda: self.allow_requested.emit(self.command))

        deny_button = QPushButton("Negar")
        deny_button.setObjectName("denyButton")
        deny_button.clicked.connect(lambda: self.deny_requested.emit(self.command))

        actions = QHBoxLayout()
        actions.setContentsMargins(0, 0, 0, 0)
        actions.setSpacing(8)
        actions.addStretch(1)
        actions.addWidget(allow_button)
        actions.addWidget(deny_button)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(10)
        layout.addWidget(title)
        layout.addWidget(command_view)
        layout.addLayout(actions)


class MessageCard(QFrame):
    apply_code_requested = Signal(str)

    def __init__(self, sender: str, text: str, role: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("messageCard")
        self.setProperty("role", role)
        self.setMaximumWidth(760)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)

        sender_label = QLabel(sender)
        sender_label.setObjectName("messageSender")
        sender_label.setProperty("role", role)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
        layout.addWidget(sender_label)
        self._append_content(layout, text)

    def _append_content(self, layout: QVBoxLayout, text: str) -> None:
        cursor = 0
        for match in FENCED_CODE_RE.finditer(text):
            markdown = text[cursor : match.start()].strip()
            if markdown:
                layout.addWidget(AutoHeightMarkdown(markdown))

            language = match.group(1).strip()
            code = match.group(2)
            code_block = CodeBlockWidget(code, language)
            code_block.apply_requested.connect(self.apply_code_requested.emit)
            layout.addWidget(code_block)
            cursor = match.end()

        markdown = text[cursor:].strip()
        if markdown:
            layout.addWidget(AutoHeightMarkdown(markdown))
        elif cursor == 0:
            layout.addWidget(AutoHeightMarkdown(text))


class ChatWidget(QWidget):
    send_requested = Signal(str)
    stop_requested = Signal()
    apply_code_requested = Signal(str)
    approval_allow_requested = Signal(str)
    approval_deny_requested = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("chatPanel")
        self._build_ui()

    def _build_ui(self) -> None:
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

        input_font = QFont("Segoe UI")
        input_font.setPointSize(10)
        self.prompt_input.setFont(input_font)

        self.send_button = QPushButton("Enviar")
        self.send_button.setObjectName("sendButton")
        self.send_button.clicked.connect(self._emit_prompt)

        self.stop_button = QPushButton("Parar")
        self.stop_button.setObjectName("stopButton")
        self.stop_button.setEnabled(False)
        self.stop_button.clicked.connect(self.stop_requested.emit)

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

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.scroll_area, 1)
        layout.addWidget(footer)

    @Slot()
    def _emit_prompt(self) -> None:
        prompt = self.prompt_input.toPlainText().strip()
        if prompt:
            self.send_requested.emit(prompt)

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if watched is self.prompt_input and event.type() == QEvent.KeyPress:
            if event.key() in (Qt.Key_Return, Qt.Key_Enter) and event.modifiers() == Qt.NoModifier:
                self._emit_prompt()
                return True
        return super().eventFilter(watched, event)

    def clear_prompt(self) -> None:
        self.prompt_input.clear()

    def clear_messages(self) -> None:
        while self.messages_layout.count() > 1:
            item = self.messages_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def set_waiting(self, waiting: bool) -> None:
        self.prompt_input.setDisabled(waiting)
        self.send_button.setDisabled(waiting)
        self.stop_button.setEnabled(waiting)
        self.send_button.setText("Aguarde" if waiting else "Enviar")
        if not waiting:
            self.prompt_input.setFocus()

    def append_user_message(self, text: str) -> None:
        self._append_message("Você", text, "user", Qt.AlignRight)

    def append_assistant_message(self, text: str) -> None:
        self._append_message("Codex", text, "assistant", Qt.AlignLeft)

    def append_system_message(self, text: str) -> None:
        self._append_message("CodexGUI", text, "assistant", Qt.AlignLeft)

    def append_approval_request(self, command: str) -> None:
        card = ApprovalCard(command)
        card.allow_requested.connect(self.approval_allow_requested.emit)
        card.deny_requested.connect(self.approval_deny_requested.emit)
        self._append_row(card, Qt.AlignLeft)

    def _append_message(self, sender: str, text: str, role: str, alignment: Qt.AlignmentFlag) -> None:
        card = MessageCard(sender, text, role)
        card.apply_code_requested.connect(self.apply_code_requested.emit)
        self._append_row(card, alignment)

    def _append_row(self, card: QWidget, alignment: Qt.AlignmentFlag) -> None:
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
