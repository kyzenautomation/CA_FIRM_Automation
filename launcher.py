import os
import shutil
import sys
import time
import webbrowser
from pathlib import Path
from threading import Thread
from urllib.request import urlopen

import uvicorn


def _setup_user_data_dir(app_dir: Path) -> Path:
    # In packaged builds, redirect persistent state to %USERPROFILE%/Documents/Kyzen
    # so it survives uninstall/reinstall and lives outside Program Files.
    # On first run, seeds the SQLite DB from the bundled default.
    user_root = Path(os.environ.get("USERPROFILE", str(Path.home()))) / "Documents" / "Kyzen"
    (user_root / "data").mkdir(parents=True, exist_ok=True)
    (user_root / "vault").mkdir(parents=True, exist_ok=True)

    user_db = user_root / "data" / "kyzen_local.db"
    bundled_db = app_dir / "data" / "kyzen_local.db"
    if not user_db.exists() and bundled_db.exists():
        shutil.copy2(bundled_db, user_db)

    os.environ["DATABASE_URL"] = f"sqlite:///{user_db.as_posix()}"
    os.environ["LOCAL_VAULT_ROOT"] = str(user_root / "vault")
    return user_root


def main() -> None:
    if getattr(sys, "frozen", False):
        app_dir = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
        _setup_user_data_dir(app_dir)
    else:
        app_dir = Path(__file__).resolve().parent

    os.chdir(app_dir)


    from api.main import app
    from core.config import settings

    host = settings.host or "127.0.0.1"
    port = settings.port or 8000
    app_url = f"http://{host}:{port}/app/"
    health_url = f"http://{host}:{port}/health"

    def run_server() -> None:
        uvicorn.run(app, host=host, port=port, log_level="info")

    server_thread = Thread(target=run_server, daemon=True)
    server_thread.start()

    # When spawned by the Electron shell, KYZEN_ELECTRON=1 is set so the
    # default browser doesn't pop alongside the desktop window. Direct .exe
    # runs (no env var) still open the browser as before.
    open_browser = not os.environ.get("KYZEN_ELECTRON")
    for _ in range(30):
        try:
            with urlopen(health_url, timeout=1):
                if open_browser:
                    webbrowser.open(app_url)
                break
        except Exception:
            time.sleep(1)

    while server_thread.is_alive():
        time.sleep(1)


if __name__ == "__main__":
    main()
