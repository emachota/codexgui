from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QDir, Signal, Slot
from PySide6.QtWidgets import (
    QFileSystemModel,
    QLabel,
    QListWidget,
    QPushButton,
    QTreeView,
    QVBoxLayout,
    QWidget,
)


class FileExplorerWidget(QWidget):
    new_chat_requested = Signal()
    open_project_requested = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("sidebar")
        self._build_ui()

    def _build_ui(self) -> None:
        title = QLabel("CodexGUI")
        title.setObjectName("appTitle")

        self.new_chat_button = QPushButton("Novo Chat")
        self.new_chat_button.setObjectName("sidebarButton")
        self.new_chat_button.clicked.connect(self.new_chat_requested.emit)

        self.open_project_button = QPushButton("Abrir Projeto")
        self.open_project_button.setObjectName("sidebarButton")
        self.open_project_button.clicked.connect(self.open_project_requested.emit)

        project_label = QLabel("Pasta atual")
        project_label.setObjectName("sectionLabel")

        self.current_project_label = QLabel()
        self.current_project_label.setObjectName("currentProjectLabel")
        self.current_project_label.setWordWrap(True)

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

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 14, 16)
        layout.setSpacing(10)
        layout.addWidget(title)
        layout.addWidget(self.new_chat_button)
        layout.addWidget(self.open_project_button)
        layout.addWidget(project_label)
        layout.addWidget(self.current_project_label)
        layout.addWidget(files_label)
        layout.addWidget(self.file_tree, 3)
        layout.addWidget(history_label)
        layout.addWidget(self.history_list, 2)

    @Slot(str)
    def set_project_path(self, path: str) -> None:
        project_path = Path(path)
        self.current_project_label.setText(str(project_path))
        root_index = self.file_model.setRootPath(str(project_path))
        self.file_tree.setRootIndex(root_index)
        for column in range(1, self.file_model.columnCount()):
            self.file_tree.hideColumn(column)

    def add_history_item(self, prompt: str) -> None:
        title = prompt.splitlines()[0][:80]
        self.history_list.insertItem(0, title)
