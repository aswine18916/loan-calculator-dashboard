import os
import sys
import threading
import time
import webbrowser
from streamlit.web import cli as stcli


def open_browser():
    time.sleep(2)
    webbrowser.open("http://localhost:8501")


if __name__ == "__main__":

    app_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "app.py"
    )

    threading.Thread(target=open_browser, daemon=True).start()

    sys.argv = [
        "streamlit",
        "run",
        app_path,
        "--server.headless=true",
        "--server.port=8501",
        "--browser.gatherUsageStats=false",
    ]

    sys.exit(stcli.main())