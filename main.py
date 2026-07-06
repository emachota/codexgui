import sys

from PySide6.QtWidgets import QApplication

from codexgui.gui.main_window import CodexGuiWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)

    janela = CodexGuiWindow()
    janela.show()

    sys.exit(app.exec())
