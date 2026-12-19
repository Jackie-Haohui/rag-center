from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_PY = ROOT / ".venv" / "Scripts" / "python.exe"
FRONTEND = ROOT / "frontend"
COMPOSE_FILE = ROOT / "docker-compose.yml"

POSTGRES_CONTAINER = "rag-center-postgres"
ES_CONTAINER = "rag-center-elasticsearch"

IS_WINDOWS = sys.platform == "win32"


def log(msg: str) -> None:
    print(f"[start] {msg}", flush=True)


def fail(msg: str) -> "NoReturn":  # type: ignore[name-defined]
    print(f"[X] {msg}", file=sys.stderr)
    sys.exit(1)


def run(
    cmd: list[str], cwd: Path | None = None, check: bool = True
) -> subprocess.CompletedProcess:
    log("$ " + " ".join(str(c) for c in cmd))
    return subprocess.run(cmd, cwd=cwd or ROOT, check=check)


def run_quiet(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)


def find_compose() -> list[str]:
    if shutil.which("docker"):
        p = run_quiet(["docker", "compose", "version"])
        if p.returncode == 0:
            return ["docker", "compose"]
        p = run_quiet(["docker-compose", "version"])
        if p.returncode == 0:
            return ["docker-compose"]
    fail("找不到 docker / docker compose，请先安装并启动 Docker Desktop")


def docker_running() -> bool:
    return run_quiet(["docker", "info"]).returncode == 0


def container_healthy(name: str) -> bool:
    p = run_quiet(["docker", "inspect", "--format", "{{.State.Health.Status}}", name])
    return p.returncode == 0 and p.stdout.strip() == "healthy"


def container_running(name: str) -> bool:
    p = run_quiet(["docker", "inspect", "--format", "{{.State.Running}}", name])
    return p.returncode == 0 and p.stdout.strip() == "true"


def has_healthcheck(name: str) -> bool:
    p = run_quiet(
        [
            "docker",
            "inspect",
            "--format",
            "{{if .State.Health}}{{.State.Health.Status}}{{else}}none{{end}}",
            name,
        ]
    )
    return p.returncode == 0 and p.stdout.strip() != "none"


def wait_for(name: str, timeout: float = 120.0) -> None:
    log(f"等待 {name} 就绪(最多 {timeout:.0f}s)...")
    has_hc = has_healthcheck(name)
    start = time.time()
    while time.time() - start < timeout:
        # 容器启动时数据库可能还在初始化，有健康检查就等它通过再跑迁移。
        if has_hc:
            if container_healthy(name):
                log(f"{name} 已就绪")
                return
        else:
            if container_running(name):
                log(f"{name} 正在运行(未配置 healthcheck，继续)")
                return
        time.sleep(2)
    fail(f"{name} 在 {timeout:.0f}s 内未就绪，请检查: docker logs {name}")


def start_docker(with_es: bool) -> None:
    compose = find_compose()
    if not docker_running():
        fail("Docker daemon 未运行，请先启动 Docker Desktop 后再试")
    services = ["postgres"] + (["elasticsearch"] if with_es else [])
    run(compose + ["-f", str(COMPOSE_FILE), "up", "-d", *services])
    wait_for(POSTGRES_CONTAINER)
    if with_es:
        wait_for(ES_CONTAINER)


# 等数据库就绪再跑迁移，失败时直接停止启动，避免新代码访问旧表。
def run_migrations() -> None:
    if not VENV_PY.exists():
        fail(f"未找到虚拟环境: {VENV_PY}")
    run([str(VENV_PY), "-m", "alembic", "upgrade", "head"])


def start_backend(procs: list[tuple[str, subprocess.Popen]]) -> None:
    if not VENV_PY.exists():
        fail(f"未找到虚拟环境: {VENV_PY}")
    cmd = [
        str(VENV_PY),
        "-m",
        "uvicorn",
        "app.main:app",
        "--host",
        "0.0.0.0",
        "--port",
        "8000",
    ]
    log("$ " + " ".join(cmd))
    procs.append(("backend", subprocess.Popen(cmd, cwd=ROOT)))


def start_frontend(procs: list[tuple[str, subprocess.Popen]]) -> None:
    if not (FRONTEND / "node_modules").exists():
        log("首次启动，安装前端依赖 npm install ...")
        run(["npm", "install"], cwd=FRONTEND, check=False)
    cmd = "npm run dev"
    log("$ " + cmd)
    procs.append(("frontend", subprocess.Popen(cmd, cwd=FRONTEND, shell=True)))


def shutdown(procs: list[tuple[str, subprocess.Popen]]) -> None:
    print("\n[start] 正在关闭...")
    for name, p in reversed(procs):
        if p.poll() is None:
            p.terminate()
    # 给子进程一点时间退出
    time.sleep(1)
    for name, p in reversed(procs):
        if p.poll() is None:
            p.kill()
    print("[start] 已关闭")


def main() -> None:
    ap = argparse.ArgumentParser(description="一键启动 RAG Center")
    ap.add_argument("--with-es", action="store_true", help="额外启动 elasticsearch")
    ap.add_argument(
        "--skip-db", action="store_true", help="跳过 Docker(数据库已在运行)"
    )
    ap.add_argument("--skip-migrate", action="store_true", help="跳过 alembic 迁移")
    ap.add_argument("--backend-only", action="store_true", help="只启动后端")
    ap.add_argument("--frontend-only", action="store_true", help="只启动前端")
    args = ap.parse_args()

    procs: list[tuple[str, subprocess.Popen]] = []

    try:
        if not args.frontend_only:
            if not args.skip_db:
                start_docker(args.with_es)
            if not args.skip_migrate:
                run_migrations()
            start_backend(procs)

        if not args.backend_only:
            start_frontend(procs)

        log("启动完成")
        log("前端: http://localhost:5173")
        log("后端: http://localhost:8000/docs")

        # 等待，直到某个进程退出或用户 Ctrl+C
        while any(p.poll() is None for _, p in procs):
            time.sleep(0.5)

        # 有进程退出，检查并提示
        for name, p in procs:
            code = p.poll()
            if code is not None:
                fail(f"{name} 意外退出，退出码 {code}")

    except KeyboardInterrupt:
        pass
    finally:
        shutdown(procs)


if __name__ == "__main__":
    main()
