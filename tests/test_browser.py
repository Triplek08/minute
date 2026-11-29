"""Starts the app the way the README does and opens it in a real browser.

The other tests run the Python code directly. These two check the last step
instead: that `streamlit run app.py` starts, and that Chrome or Edge shows the
Minute screens with an estimate from the model. This is the part that can
behave differently on Windows.

The browser test is skipped when no Chrome or Edge is installed.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
START_LIMIT_SECONDS = 120
BROWSER_LIMIT_SECONDS = 90

BROWSER_PATHS = (
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
)
BROWSER_COMMANDS = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge")

ESTIMATE_ON_SCREEN = """(() => {
  const frame = document.querySelector('iframe[title$="minute_screens"]');
  if (!frame || !frame.contentDocument) return null;
  const field = frame.contentDocument.getElementById('eta-range');
  return field ? field.textContent : null;
})()"""

FILE_TYPES = """(async () => {
  const frame = document.querySelector('iframe[title$="minute_screens"]');
  const folder = frame.src.split('index.html')[0];
  const found = {};
  for (const name of ['index.html', 'minute.js']) {
    const reply = await fetch(folder + name);
    found[name] = reply.status + ' ' + reply.headers.get('content-type');
  }
  return JSON.stringify(found);
})()"""

CHOOSE_LARGE_ORDER = """(() => {
  const frame = document.querySelector('iframe[title$="minute_screens"]');
  frame.contentDocument.querySelector('.size-chip[data-size="large"]').click();
  return true;
})()"""


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def find_browser() -> str | None:
    chosen = os.environ.get("CHROME_PATH")
    if chosen and Path(chosen).is_file():
        return chosen
    for path in BROWSER_PATHS:
        if Path(path).is_file():
            return path
    for command in BROWSER_COMMANDS:
        found = shutil.which(command)
        if found:
            return found
    return None


def stop(process: subprocess.Popen) -> None:
    process.terminate()
    try:
        process.wait(timeout=15)
    except subprocess.TimeoutExpired:
        process.kill()


@pytest.fixture(scope="module")
def app_address():
    """Run `streamlit run app.py` and wait until it answers."""
    port = free_port()
    process = subprocess.Popen(
        [
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.headless", "true",
            "--server.address", "127.0.0.1",
            "--server.port", str(port),
        ],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    address = f"http://127.0.0.1:{port}"
    try:
        deadline = time.monotonic() + START_LIMIT_SECONDS
        while True:
            assert process.poll() is None, "Streamlit stopped before it finished starting"
            assert time.monotonic() < deadline, "Streamlit did not start in time"
            try:
                with urllib.request.urlopen(f"{address}/_stcore/health", timeout=2) as reply:
                    if reply.read().decode().strip() == "ok":
                        break
            except OSError:
                pass
            time.sleep(0.5)
        yield address
    finally:
        stop(process)


def test_streamlit_starts_and_serves_the_page(app_address):
    with urllib.request.urlopen(app_address, timeout=10) as page:
        assert page.status == 200
        assert "text/html" in page.headers["Content-Type"]


class Browser:
    """A very small remote control for headless Chrome or Edge."""

    def __init__(self, connection):
        self.connection = connection
        self.sent = 0

    def call(self, method: str, **params):
        self.sent += 1
        self.connection.send(json.dumps({"id": self.sent, "method": method, "params": params}))
        while True:
            message = json.loads(self.connection.recv(timeout=30))
            if message.get("id") == self.sent:
                assert "error" not in message, message
                return message["result"]

    def read(self, script: str, wait_for_promise: bool = False):
        result = self.call("Runtime.evaluate", expression=script, returnByValue=True, awaitPromise=wait_for_promise)
        assert "exceptionDetails" not in result, result
        return result["result"].get("value")

    def wait_for(self, script: str, accept) -> str:
        deadline = time.monotonic() + BROWSER_LIMIT_SECONDS
        value = None
        while time.monotonic() < deadline:
            value = self.read(script)
            if value is not None and accept(value):
                return value
            time.sleep(0.5)
        raise AssertionError(f"The screen never showed what was expected. Last value: {value!r}")


@pytest.fixture()
def browser(tmp_path):
    client = pytest.importorskip("websockets.sync.client")
    program = find_browser()
    if program is None:
        pytest.skip("Chrome or Edge is not installed")

    port = free_port()
    process = subprocess.Popen(
        [
            program, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-first-run",
            "--no-default-browser-check", f"--remote-debugging-port={port}",
            f"--user-data-dir={tmp_path / 'browser-profile'}", "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        deadline = time.monotonic() + 60
        socket_address = None
        while socket_address is None:
            assert time.monotonic() < deadline, "The browser did not start in time"
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=2) as reply:
                    pages = [target for target in json.load(reply) if target.get("type") == "page"]
                    if pages:
                        socket_address = pages[0]["webSocketDebuggerUrl"]
            except OSError:
                time.sleep(0.3)
        with client.connect(socket_address, max_size=None, open_timeout=20) as connection:
            yield Browser(connection)
    finally:
        stop(process)


def test_browser_shows_the_screens_with_a_model_estimate(app_address, browser):
    window = re.compile(r"^\d+–\d+$")
    browser.call("Page.enable")
    browser.call("Page.navigate", url=app_address)

    # The design file opens with the made-up window 24–29. The app must replace it.
    first = browser.wait_for(ESTIMATE_ON_SCREEN, lambda text: window.match(text) and text != "24–29")

    # The screens' own files must arrive as a web page and a script.
    file_types = json.loads(browser.read(FILE_TYPES, wait_for_promise=True))
    assert file_types["index.html"].startswith("200 text/html"), file_types
    assert file_types["minute.js"].startswith("200 ") and "javascript" in file_types["minute.js"], file_types

    # Choosing a bigger order goes to Python and back, and the estimate goes up.
    browser.read(CHOOSE_LARGE_ORDER)
    second = browser.wait_for(ESTIMATE_ON_SCREEN, lambda text: window.match(text) and text != first)
    assert int(second.split("–")[0]) > int(first.split("–")[0])
