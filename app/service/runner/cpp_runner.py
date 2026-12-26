import os

from app.utils.sandbox import (
    prepare_workspace_permissions,
    run_compile_container,
    run_exec_container,
    runner_workspace,
)

TIMEOUT = 2.5


def run_cpp(code: str, input_data: str = "") -> dict:
    with runner_workspace() as tmp_dir:
        path = os.path.join(tmp_dir, "main.cpp")
        with open(path, "w", encoding="utf-8") as f:
            f.write(code)

        compile_res = run_compile_container(
            image="juiz-cpp",
            cmd=["g++", "/app/main.cpp", "-O2", "-o", "/app/main"],
            tmp_dir=tmp_dir,
        )
        if not compile_res["ok"]:
            return {
                "stdout": "",
                "stderr": compile_res["stderr"],
                "exit_code": compile_res["exit_code"],
                "status": "RUNTIME_ERROR",
            }

        prepare_workspace_permissions(tmp_dir, executable_names={"main"})
        return run_exec_container(
            image="juiz-cpp",
            cmd=["/app/main"],
            tmp_dir=tmp_dir,
            input_data=input_data,
            timeout=TIMEOUT,
        )
