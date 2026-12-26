from __future__ import annotations

import argparse
import ctypes
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

APP_NAME = "SABT"
PORTAL_URL = "http://127.0.0.1:8000/portal/"
HEALTH_URL = "http://127.0.0.1:8000/health"


def resource_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parents[2]


def install_root() -> Path:
    return Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else resource_root()


def configure_environment() -> tuple[Path, Path, Path]:
    local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        raise RuntimeError("SABT must run inside a Windows user session.")
    base = Path(local_app_data) / APP_NAME
    data_dir = Path(os.environ.setdefault("SABT_DATA_DIR", str(base / "data"))).expanduser()
    log_dir = Path(os.environ.setdefault("SABT_LOG_DIR", str(base / "logs"))).expanduser()
    run_dir = Path(os.environ.setdefault("SABT_RUN_DIR", str(base / "run"))).expanduser()
    for directory in (data_dir, log_dir, run_dir):
        directory.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("PYTHONUTF8", "1")
    return data_dir, log_dir, run_dir


def run_migrations() -> None:
    from alembic import command
    from alembic.config import Config
    from app.db.config import get_database_url

    root = resource_root()
    config_path, scripts_path = root / "alembic.ini", root / "alembic"
    if not config_path.is_file() or not scripts_path.is_dir():
        raise RuntimeError("Bundled Alembic migration files are missing.")
    config = Config(str(config_path))
    config.set_main_option("script_location", str(scripts_path))
    config.set_main_option("sqlalchemy.url", get_database_url().replace("%", "%%"))
    command.upgrade(config, "head")


def bootstrap_status() -> str:
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.bootstrap import get_bootstrap_status
    from app.db.config import get_database_url

    engine = create_engine(get_database_url(), connect_args={"check_same_thread": False, "timeout": 30})
    try:
        with Session(engine) as db:
            return get_bootstrap_status(db)
    finally:
        engine.dispose()


def _pid_file(run_dir: Path) -> Path:
    return run_dir / "server.pid"


def _process_image_path(process_id: int) -> str | None:
    if os.name != "nt":
        return None
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    open_process = kernel32.OpenProcess
    open_process.argtypes = [ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
    open_process.restype = ctypes.c_void_p
    query_image = kernel32.QueryFullProcessImageNameW
    query_image.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_ulong)]
    query_image.restype = ctypes.c_int
    close_handle = kernel32.CloseHandle
    close_handle.argtypes = [ctypes.c_void_p]
    handle = open_process(0x1000, 0, process_id)
    if not handle:
        return None
    try:
        buffer = ctypes.create_unicode_buffer(32768)
        size = ctypes.c_ulong(len(buffer))
        if not query_image(handle, 0, buffer, ctypes.byref(size)):
            return None
        return buffer.value
    finally:
        close_handle(handle)


def _is_sabt_process(process_id: int) -> bool:
    image_path = _process_image_path(process_id)
    if not image_path:
        return False
    return os.path.normcase(os.path.abspath(image_path)) == os.path.normcase(os.path.abspath(sys.executable))


def _read_pid(path: Path) -> int | None:
    try:
        value = int(path.read_text(encoding="ascii").strip())
        return value if value > 0 else None
    except (OSError, ValueError):
        return None


def _health_is_ready() -> bool:
    try:
        with urllib.request.urlopen(HEALTH_URL, timeout=1) as response:
            return response.status == 200
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def command_setup() -> int:
    data_dir, _, _ = configure_environment()
    run_migrations()
    status = bootstrap_status()
    print("SABT setup completed.")
    print(f"Data directory: {data_dir}")
    print(f"Administrator status: {status}")
    if status == "needs-admin":
        print("Next: run the Create initial administrator shortcut.")
    return 0


def command_status() -> int:
    configure_environment()
    print(bootstrap_status())
    return 0


def command_bootstrap() -> int:
    configure_environment()
    run_migrations()
    from app.bootstrap import main as bootstrap_main
    return bootstrap_main([])


def command_backup(arguments: list[str]) -> int:
    configure_environment()
    from app.backup import main as backup_main
    return backup_main(arguments)


def command_serve() -> int:
    configure_environment()
    os.chdir(install_root())
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000, log_config=None, access_log=True)
    return 0


def command_start() -> int:
    _, log_dir, run_dir = configure_environment()
    if os.name != "nt":
        raise RuntimeError("The packaged SABT launcher supports Windows only.")
    run_migrations()
    pid_path = _pid_file(run_dir)
    existing_pid = _read_pid(pid_path)
    if existing_pid and _is_sabt_process(existing_pid):
        if _health_is_ready():
            print(f"SABT is already running at {PORTAL_URL}")
            if os.environ.get("SABT_NO_BROWSER") != "1":
                webbrowser.open(PORTAL_URL)
            return 0
        raise RuntimeError(f"SABT process {existing_pid} exists but Health is unavailable. Inspect {log_dir / 'server-error.log'}.")
    pid_path.unlink(missing_ok=True)

    executable = Path(sys.executable).resolve()
    command = [str(executable), "serve"] if getattr(sys, "frozen", False) else [
        sys.executable, str(Path(__file__).resolve()), "serve"
    ]
    flags = (
        getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
        | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
        | getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    )
    with (log_dir / "server.log").open("a", encoding="utf-8") as stdout, (
        log_dir / "server-error.log"
    ).open("a", encoding="utf-8") as stderr:
        process = subprocess.Popen(
            command, cwd=str(install_root()), stdin=subprocess.DEVNULL,
            stdout=stdout, stderr=stderr, creationflags=flags, close_fds=True,
        )
    pid_path.write_text(str(process.pid), encoding="ascii")

    for _ in range(40):
        if _health_is_ready():
            status = bootstrap_status()
            print(f"SABT is ready at {PORTAL_URL}")
            if status == "needs-admin":
                print("No administrator exists yet. Run the Create initial administrator shortcut.")
            if os.environ.get("SABT_NO_BROWSER") != "1":
                webbrowser.open(PORTAL_URL)
            return 0
        if process.poll() is not None:
            pid_path.unlink(missing_ok=True)
            raise RuntimeError(f"SABT server exited during startup. Inspect {log_dir / 'server-error.log'}.")
        time.sleep(0.5)
    command_stop()
    raise RuntimeError(f"SABT did not become healthy. Inspect {log_dir / 'server-error.log'}.")


def command_stop() -> int:
    _, _, run_dir = configure_environment()
    pid_path = _pid_file(run_dir)
    process_id = _read_pid(pid_path)
    if process_id is None:
        pid_path.unlink(missing_ok=True)
        print("SABT is not running.")
        return 0
    if not _is_sabt_process(process_id):
        pid_path.unlink(missing_ok=True)
        print("Removed a stale SABT PID file; the referenced process was not SABT.")
        return 0

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    open_process = kernel32.OpenProcess
    open_process.argtypes = [ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
    open_process.restype = ctypes.c_void_p
    terminate = kernel32.TerminateProcess
    terminate.argtypes = [ctypes.c_void_p, ctypes.c_uint]
    terminate.restype = ctypes.c_int
    wait = kernel32.WaitForSingleObject
    wait.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
    wait.restype = ctypes.c_ulong
    close_handle = kernel32.CloseHandle
    close_handle.argtypes = [ctypes.c_void_p]
    handle = open_process(0x0001 | 0x00100000, 0, process_id)
    if not handle:
        pid_path.unlink(missing_ok=True)
        print("SABT process has already exited.")
        return 0
    try:
        if not terminate(handle, 0):
            raise ctypes.WinError(ctypes.get_last_error())
        if wait(handle, 10000) != 0:
            raise RuntimeError(f"SABT process {process_id} did not stop within 10 seconds.")
    finally:
        close_handle(handle)
    pid_path.unlink(missing_ok=True)
    print("SABT stopped.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="SABT", description="SABT local Windows application manager.")
    parser.add_argument("--version", action="version", version="SABT 0.1.0")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("setup", help="Prepare local data and apply migrations.")
    commands.add_parser("status", help="Show first-administrator setup status.")
    commands.add_parser("bootstrap", help="Interactively create the first administrator.")
    backup = commands.add_parser("backup", help="Create or restore a SQLite backup.")
    backup.add_argument("backup_args", nargs=argparse.REMAINDER)
    commands.add_parser("start", help="Start SABT and open the local portal.")
    commands.add_parser("stop", help="Stop the SABT local server.")
    commands.add_parser("serve", help=argparse.SUPPRESS)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.command == "setup":
            return command_setup()
        if args.command == "status":
            return command_status()
        if args.command == "bootstrap":
            return command_bootstrap()
        if args.command == "backup":
            return command_backup(args.backup_args)
        if args.command == "start":
            return command_start()
        if args.command == "stop":
            return command_stop()
        if args.command == "serve":
            return command_serve()
        parser.error("Unknown command.")
    except Exception as exc:
        print(f"SABT: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
