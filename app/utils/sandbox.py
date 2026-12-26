import logging
import os
import subprocess
import tempfile
import uuid
from contextlib import contextmanager

BASE_RUNNER_DIR = "/tmp/juiz_runners"
MAX_OUTPUT_CHARS = 65536
DEFAULT_COMPILE_TIMEOUT = 15.0
DEFAULT_EXEC_TIMEOUT = 2.5

os.makedirs(BASE_RUNNER_DIR, exist_ok=True)
os.chmod(BASE_RUNNER_DIR, 0o755)


def _truncate(text: str | None, limit: int = MAX_OUTPUT_CHARS) -> str:
    if not text:
        return ""
    if len(text) <= limit:
        return text
    return text[:limit] + "\n... [output truncated]"


def _force_remove_container(container_name: str) -> None:
    """Garante remocao forcada de container efemero para evitar zumbis em TLE."""
    try:
        subprocess.run(
            ["docker", "rm", "-f", container_name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
    except Exception:
        logging.exception("Falha ao remover container efemero %s", container_name)


@contextmanager
def runner_workspace():
    """Cria workspace temporario isolado com permissoes seguras para user nobody."""
    os.makedirs(BASE_RUNNER_DIR, exist_ok=True)
    os.chmod(BASE_RUNNER_DIR, 0o755)
    with tempfile.TemporaryDirectory(dir=BASE_RUNNER_DIR) as tmp_dir:
        os.chmod(tmp_dir, 0o755)
        yield tmp_dir


def prepare_workspace_permissions(tmp_dir: str, executable_names: set[str] | None = None) -> None:
    """Ajusta permissoes para leitura/execucao por UID 65534 antes do mount :ro."""
    executable_names = executable_names or set()
    os.chmod(tmp_dir, 0o755)
    for root, dirs, files in os.walk(tmp_dir):
        os.chmod(root, 0o755)
        for d in dirs:
            os.chmod(os.path.join(root, d), 0o755)
        for fname in files:
            fpath = os.path.join(root, fname)
            mode = 0o755 if fname in executable_names else 0o644
            os.chmod(fpath, mode)


def run_compile_container(
    image: str,
    cmd: list[str],
    tmp_dir: str,
    timeout: float = DEFAULT_COMPILE_TIMEOUT,
    memory: str = "512m",
    cpus: str = "1.0",
    pids_limit: int = 128,
) -> dict:
    """Compila codigo em container sem rede, sem privilegios e com timeout rigido."""
    container_name = f"oj-comp-{uuid.uuid4().hex[:12]}"
    os.chmod(tmp_dir, 0o777)

    docker_cmd = [
        "docker", "run", "--rm",
        "--name", container_name,
        "--network", "none",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges:true",
        "--memory", memory,
        "--memory-swap", memory,
        "--cpus", cpus,
        "--pids-limit", str(pids_limit),
        "--ulimit", "fsize=20971520:20971520",
        "--tmpfs", "/tmp:rw,nosuid,nodev,size=64m",
        "-e", "HOME=/tmp",
        "-v", f"{tmp_dir}:/app:rw",
        image,
        *cmd,
    ]

    try:
        proc = subprocess.run(
            docker_cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if proc.returncode != 0:
            return {
                "ok": False,
                "stderr": _truncate((proc.stdout or "") + (proc.stderr or "")),
                "exit_code": proc.returncode,
            }
        return {"ok": True, "stderr": "", "exit_code": 0}

    except subprocess.TimeoutExpired:
        _force_remove_container(container_name)
        return {
            "ok": False,
            "stderr": "Compilation Time Limit Exceeded",
            "exit_code": -1,
        }
    except Exception:
        _force_remove_container(container_name)
        logging.exception("Erro interno durante compilacao em sandbox")
        return {
            "ok": False,
            "stderr": "Internal compilation error",
            "exit_code": -1,
        }


def run_exec_container(
    image: str,
    cmd: list[str],
    tmp_dir: str,
    input_data: str = "",
    timeout: float = DEFAULT_EXEC_TIMEOUT,
    memory: str = "256m",
    cpus: str = "0.5",
    pids_limit: int = 64,
) -> dict:
    """Executa codigo nao confiavel em sandbox hardened (non-root, --network none, :ro)."""
    container_name = f"oj-exec-{uuid.uuid4().hex[:12]}"

    docker_cmd = [
        "docker", "run", "--rm", "-i",
        "--name", container_name,
        "--network", "none",
        "--read-only",
        "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=64m",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges:true",
        "--user", "65534:65534",
        "--memory", memory,
        "--memory-swap", memory,
        "--cpus", cpus,
        "--pids-limit", str(pids_limit),
        "--ulimit", "nofile=128:128",
        "--ulimit", "fsize=10485760:10485760",
        "-e", "HOME=/tmp",
        "-e", "PYTHONDONTWRITEBYTECODE=1",
        "-v", f"{tmp_dir}:/app:ro",
        image,
        *cmd,
    ]

    try:
        proc = subprocess.run(
            docker_cmd,
            input=input_data,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return {
            "stdout": _truncate(proc.stdout),
            "stderr": _truncate(proc.stderr),
            "exit_code": proc.returncode,
            "status": "OK" if proc.returncode == 0 else "RUNTIME_ERROR",
        }

    except subprocess.TimeoutExpired:
        _force_remove_container(container_name)
        return {
            "stdout": "",
            "stderr": "Time Limit Exceeded",
            "exit_code": -1,
            "status": "TLE",
        }
    except Exception:
        _force_remove_container(container_name)
        logging.exception("Erro interno durante execucao em sandbox")
        return {
            "stdout": "",
            "stderr": "Internal execution error",
            "exit_code": -1,
            "status": "RUNTIME_ERROR",
        }
