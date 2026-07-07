import sys
from pathlib import Path

try:
    from PySide6.QtWidgets import QApplication
except ModuleNotFoundError as exc:
    if exc.name != "PySide6":
        raise

    venv_python = Path(__file__).resolve().parent / ".venv" / "bin" / "python"
    if venv_python.exists() and Path(sys.executable).absolute() != venv_python:
        import os

        os.execv(str(venv_python), [str(venv_python), *sys.argv])

    raise

from codexgui.gui.main_window import CodexGuiWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)

    janela = CodexGuiWindow()
    janela.show()

    sys.exit(app.exec())
