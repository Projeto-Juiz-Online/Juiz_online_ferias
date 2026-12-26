# ADR-001: Hardening do Sandbox Efêmero do Online Judge

- **Status:** Aceito e verificado em produção (Debian 13 + Docker CE 29.5.3)
- **Contexto:** O Online Judge executa submissões arbitrárias de usuários externos em Python, C, C++, Java e C# recebidas via Cloudflare Tunnel (`127.0.0.1:5000`). Anteriormente, `app/utils/sandbox.py` estava vazio (`0 bytes`) e os runners executavam `docker run --rm` como `root`, com rede ativa, filesystem gravável, sem limites de PIDs/RAM/CPU, e deixando contêineres zumbis a 100% CPU em `TLE` (além de bug de exceção no `python_runner.py` que ocultava `TimeoutExpired`).

## Decisão Arquitetural
Centralizar compilação e execução em `app/utils/sandbox.py` usando contêineres efêmeros nomeados (`oj-comp-<uuid>` / `oj-exec-<uuid>`) com:
1. **Isolamento de Rede Total:** `--network none` tanto na compilação quanto na execução. Para C#, a imagem `juiz-csharp` pré-aquece `dotnet restore` e `dotnet build` em build time para operar 100% offline.
2. **Menor Privilégio e Imutabilidade:** `--user 65534:65534` (`nobody:nogroup`), `--read-only`, `--tmpfs /tmp:rw,noexec,nosuid,nodev,size=64m`, `--cap-drop=ALL`, `--security-opt=no-new-privileges:true`, e montagem do diretório da submissão como `/app:ro` na etapa de execução.
3. **Contenção de Recursos (DoS / Fork Bomb):** `--memory=256m --memory-swap=256m --cpus=0.5 --pids-limit=64` (`128` para Java/C#), `--ulimit nofile=128:128`, `--ulimit fsize=10485760:10485760`.
4. **Prevenção de Zumbis em `TLE`:** captura explícita de `subprocess.TimeoutExpired` antes de `Exception`, seguida de `docker rm -f <container_name>` imediato e retorno sanitizado (`Time Limit Exceeded`, sem vazar caminhos internos).

## Consequências e Evidências Verificadas
- **Positivas:** Todas as 5 linguagens (Python, C, C++, Java, C#) retornaram `OK` com `stdin`/`stdout`; testes dentro do sandbox comprovaram `UID=65534`, bloqueio de sockets externos/loopback (`OSError`/`ConnectionRefusedError`), bloqueio de escrita em `/app` e `/etc`, contenção imediata de fork bomb (`exit_code 137`) e `0` contêineres órfãos após `TLE`.
- **Trade-off conhecido:** O contêiner `online_judge_flask` ainda monta `/var/run/docker.sock` para disparar os contêineres irmãos; a próxima evolução planejada é interpor um socket proxy restrito ou migrar para worker assíncrono isolado.
