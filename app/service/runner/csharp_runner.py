import os

from app.utils.sandbox import (
    prepare_workspace_permissions,
    run_compile_container,
    run_exec_container,
    runner_workspace,
)

TIMEOUT = 2.5

_CSPROJ_CONTENTS = (
    '<Project Sdk="Microsoft.NET.Sdk">\n'
    '  <PropertyGroup>\n'
    '    <OutputType>Exe</OutputType>\n'
    '    <TargetFramework>net8.0</TargetFramework>\n'
    '    <ImplicitUsings>enable</ImplicitUsings>\n'
    '    <Nullable>enable</Nullable>\n'
    '  </PropertyGroup>\n'
    '</Project>\n'
)


def run_csharp(code: str, input_data: str = "") -> dict:
    with runner_workspace() as tmp_dir:
        source_path = os.path.join(tmp_dir, "Program.cs")
        project_path = os.path.join(tmp_dir, "Main.csproj")

        with open(source_path, "w", encoding="utf-8") as f:
            f.write(code)
        with open(project_path, "w", encoding="utf-8") as f:
            f.write(_CSPROJ_CONTENTS)

        compile_res = run_compile_container(
            image="juiz-csharp",
            cmd=[
                "dotnet",
                "build",
                "/app/Main.csproj",
                "-c",
                "Release",
                "--nologo",
            ],
            tmp_dir=tmp_dir,
            memory="768m",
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
            image="juiz-csharp",
            cmd=["dotnet", "/app/bin/Release/net8.0/Main.dll"],
            tmp_dir=tmp_dir,
            input_data=input_data,
            timeout=TIMEOUT,
            pids_limit=128,
        )
