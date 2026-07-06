APP_STYLESHEET = """
QMainWindow,
QWidget {
    background-color: #121417;
    color: #f2f4f8;
    font-family: "Inter", "Segoe UI", "Noto Sans", sans-serif;
    font-size: 14px;
}

QLabel#titleLabel {
    color: #ffffff;
    font-size: 20px;
    font-weight: 700;
    padding: 12px 4px;
}

QTextEdit#conversationView {
    background-color: #181b20;
    border: 1px solid #2b3038;
    border-radius: 8px;
    color: #e8ecf2;
    padding: 12px;
    selection-background-color: #2f6fed;
}

QLineEdit#promptInput {
    background-color: #181b20;
    border: 1px solid #343a45;
    border-radius: 8px;
    color: #ffffff;
    padding: 11px 12px;
}

QLineEdit#promptInput:focus {
    border-color: #5b8cff;
}

QPushButton#sendButton {
    background-color: #2f6fed;
    border: 0;
    border-radius: 8px;
    color: #ffffff;
    font-weight: 700;
    min-width: 110px;
    padding: 11px 18px;
}

QPushButton#sendButton:hover {
    background-color: #3d7cff;
}

QPushButton#sendButton:pressed {
    background-color: #255dcc;
}

QPushButton#sendButton:disabled,
QLineEdit#promptInput:disabled {
    background-color: #22262d;
    color: #7b8494;
}
"""
