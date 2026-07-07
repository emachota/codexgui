from __future__ import annotations

import subprocess
from pathlib import Path

from PySide6.QtCore import QObject, Signal, Slot
from PySide6.QtWidgets import QFileDialog, QWidget

from codexgui.backend.codex_process import CodexProcess


class ProjectManager(QObject):
    project_changed = Signal(str)

    def __init__(self, codex: CodexProcess, initial_path: Path | None = None) -> None:
        super().__init__()
        self.codex = codex
        self.project_path = initial_path or Path.cwd()
        self.set_project(self.project_path)

    @Slot()
    def choose_workspace(self, parent: QWidget | None = None) -> None:
        directory = QFileDialog.getExistingDirectory(parent, "Abrir Projeto", str(self.project_path))
        if directory:
            self.set_project(Path(directory))

    def set_project(self, path: str | Path) -> None:
        self.project_path = Path(path)
        self.codex.set_workspace(self.project_path)
        self.project_changed.emit(str(self.project_path))

    def apply_code_change(self, code: str) -> str:
        patch = code.strip("\r\n") + "\n"
        if not self._looks_like_patch(patch):
            return (
                "Não apliquei a alteração: o bloco precisa estar em formato `diff`/`patch` "
                "para ser aplicado automaticamente."
            )

        check = subprocess.run(
            ["git", "apply", "--check", "--whitespace=nowarn"],
            cwd=self.project_path,
            input=patch,
            capture_output=True,
            text=True,
            check=False,
        )
        if check.returncode != 0:
            error = check.stderr.strip() or check.stdout.strip()
            return f"Não foi possível aplicar o patch:\n\n```text\n{error}\n```"

        result = subprocess.run(
            ["git", "apply", "--whitespace=nowarn"],
            cwd=self.project_path,
            input=patch,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            error = result.stderr.strip() or result.stdout.strip()
            return f"Erro ao aplicar o patch:\n\n```text\n{error}\n```"

        return "Alteração aplicada ao workspace atual."

    def _looks_like_patch(self, text: str) -> bool:
        return (
            text.startswith("diff --git ")
            or ("--- " in text and "+++ " in text and "@@" in text)
            or text.startswith("--- ")
        )
