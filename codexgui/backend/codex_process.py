import subprocess
from pathlib import Path


class CodexProcess:
    def __init__(self, command: str = "/home/orangepi/.local/bin/codex") -> None:
        self.command = command

    def ask(self, prompt: str) -> str:
        if not Path(self.command).exists():
            return f"Codex CLI não encontrado em {self.command}"

        cmd = [self.command, "exec", prompt]
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
                check=False,
            )

            if result.returncode == 0:
                return result.stdout

            error = result.stderr.strip() or result.stdout.strip()
            return f"Erro ao executar Codex:\n\n{error}"

        except subprocess.TimeoutExpired:
            return "Tempo limite excedido ao executar o Codex."
        except Exception as e:
            return f"Erro interno: {e}"
