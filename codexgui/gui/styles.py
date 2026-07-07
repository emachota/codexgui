from pathlib import Path


def load_stylesheet() -> str:
    style_path = Path(__file__).resolve().parents[2] / "style.qss"
    return style_path.read_text(encoding="utf-8")
