"""Commands for the editable Phish-Net checkout."""

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def _run(*args):
    return subprocess.call([sys.executable, "-m", *args], cwd=ROOT)


def phish():
    return _run("streamlit", "run", "streamlit_app.py", *sys.argv[1:])


def phishplus():
    return _run("streamlit", "run", "streamlit_app.py", *sys.argv[1:], "--", "--plus")


def phishtest():
    return _run("unittest", "discover", "-s", "tests", *sys.argv[1:])
