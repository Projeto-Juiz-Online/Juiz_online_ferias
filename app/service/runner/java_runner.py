import os

from app.utils.sandbox import (
    prepare_workspace_permissions,
    run_compile_container,
    run_exec_container,
    runner_workspace,
)

TIMEOUT = 2.5


def run_java(code: str, input_data: str = "") -> dict:
    with runner_workspace() as tmp_dir:
        source_path = os.path.join(tmp_dir, "Main.java")
        with open(source_path, "w", encoding="utf-8") as f:
            f.write(code)

        compile_res = run_compile_container(
            image="juiz-java",
            cmd=["javac", "/app/Main.java", "-d", "/app"],
            tmp_dir=tmp_dir,
            pids_limit=256,
        )
        if not compile_res["ok"]:
            return {
                "stdout": "",
                "stderr": compile_res["stderr"],
                "exit_code": compile_res["exit_code"],
                "status": "RUNTIME_ERROR",
            }

        prepare_workspace_permissions(tmp_dir)
        return run_exec_container(
            image="juiz-java",
            cmd=["java", "-XX:-UsePerfData", "-Xmx192m", "-cp", "/app", "Main"],
            tmp_dir=tmp_dir,
            input_data=input_data,
            timeout=TIMEOUT,
            pids_limit=128,
        )
