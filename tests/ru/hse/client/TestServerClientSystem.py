import os
import shutil
import time
from pathlib import Path
from subprocess import DEVNULL, PIPE, STDOUT, Popen, TimeoutExpired  # nosec B404
from uuid import uuid4

import pytest
import requests

from ru.hse.client.Client import Client


def _wait_server(host: str, port: int, timeout_s: float = 10.0) -> None:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            response = requests.post(
                f"http://{host}:{port}/account/balance",
                json={"login": "", "session": 0, "amount": 0},
                timeout=0.3,
            )
            ready = response.status_code == 200 and response.text.startswith("2|1|")
        except (requests.ConnectionError, requests.Timeout):
            ready = False
        if ready:
            return
        time.sleep(0.1)
    raise RuntimeError(f"Server did not start on {host}:{port} within {timeout_s}s")


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self):
        if os.getenv("SERVER_URL"):
            yield "external-server"
            return

        server_dir = Path(__file__).resolve().parents[4] / "server"
        java = shutil.which("java")
        if java is None:
            raise RuntimeError("Java 17 or newer is required for system tests")

        # Fixed JAR and argument list; the shell is not involved.
        with Popen(  # nosec B603
            [java, "-jar", "HomeTask04Java.jar"],
            cwd=server_dir,
            stdin=PIPE,
            stdout=DEVNULL,
            stderr=STDOUT,
            text=True,
        ) as process:
            try:
                _wait_server("127.0.0.1", 7000, timeout_s=12)
                yield "local-server"
            finally:
                if process.poll() is None:
                    try:
                        process.communicate(input="stop\n", timeout=5)
                    except TimeoutExpired:
                        process.terminate()
                        try:
                            process.wait(timeout=3)
                        except TimeoutExpired:
                            process.kill()
                            process.wait(timeout=3)

    def setup_method(self):
        self.client = Client(os.getenv("SERVER_URL", "http://localhost:7000"), None)

    def test_client_register_success(self):
        login = f"loginRegisterCorrect_{uuid4().hex[:16]}"

        account = self.client.register(login, "somePassword")

        assert account is not None
        assert account.active_session is not None
        assert Client.get_balance(account) == 0.0

        self.client.logout(account)

    def test_client_login_success(self):
        login = f"loginCorrectForRelogin_{uuid4().hex[:16]}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        account = self.client.login(login, "somePassword")

        assert account is not None
        assert account.active_session is not None
        assert Client.get_balance(account) == 0.0

        self.client.logout(account)
