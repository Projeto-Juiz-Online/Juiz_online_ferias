import os

from app.utils.sandbox import (
    prepare_workspace_permissions,
    run_exec_container,
    runner_workspace,
)

TIMEOUT = 5.0


def run_python(code: str, input_data: str = "") -> dict:
    with runner_workspace() as tmp_dir:
        path = os.path.join(tmp_dir, "main.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(code)

        prepare_workspace_permissions(tmp_dir)
        return run_exec_container(
            image="juiz-python",
            cmd=["python3", "/app/main.py"],
            tmp_dir=tmp_dir,
            input_data=input_data,
            timeout=TIMEOUT,
        )
