import subprocess
import threading
from pathlib import Path


class CodexProcess:
    def __init__(self, command: str = "/home/orangepi/.local/bin/codex") -> None:
        self.command = command
        self.workspace: Path | None = None
        self._lock = threading.Lock()
        self._process: subprocess.Popen[str] | None = None

    def set_workspace(self, path: str | Path) -> None:
        self.workspace = Path(path)

    def ask(self, prompt: str) -> str:
        if not Path(self.command).exists():
            return f"Codex CLI não encontrado em {self.command}"

        cmd = [self.command, "exec"]
        if self.workspace is not None:
            cmd.extend(["-C", str(self.workspace)])
        cmd.append(prompt)

        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )

            with self._lock:
                self._process = process

            try:
                stdout, stderr = process.communicate(timeout=300)
            finally:
                with self._lock:
                    if self._process is process:
                        self._process = None

            if process.returncode == 0:
                return stdout

            error = stderr.strip() or stdout.strip()
            if not error and process.returncode and process.returncode < 0:
                return "Execução interrompida."

            return f"Erro ao executar Codex:\n\n{error}"

        except subprocess.TimeoutExpired:
            self.stop()
            return "Tempo limite excedido ao executar o Codex."
        except Exception as e:
            return f"Erro interno: {e}"

    def stop(self) -> None:
        with self._lock:
            process = self._process

        if process is None or process.poll() is not None:
            return

        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
