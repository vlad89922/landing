"""
Main entry point for the Streamlit advertising landing page.

Launch this module to start the Streamlit interface described in `streamlit_app/app.py`.
"""

from __future__ import annotations

import subprocess
import sys
import os
from pathlib import Path

DEFAULT_APP_PATH = Path(__file__).resolve().parent / "streamlit_app" / "app.py"
APP_PATH = Path(
    os.environ.get("STREAMLIT_APP_PATH", str(DEFAULT_APP_PATH))
).expanduser().resolve()


def main() -> None:
    if not APP_PATH.exists():
        raise FileNotFoundError(f"Streamlit приложение не найдено: {APP_PATH}")

    command = [sys.executable, "-m", "streamlit", "run", str(APP_PATH)]
    try:
        subprocess.run(command, check=True)
    except KeyboardInterrupt:
        print("\n✨ Streamlit остановлен. Возвращайтесь, когда будете готовы продолжить! ✨")


if __name__ == "__main__":
    main()
