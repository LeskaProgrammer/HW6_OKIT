from types import SimpleNamespace
from unittest.mock import create_autospec, patch

import pytest
import requests

from ru.hse.OperationResponse import OperationResponse
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.client.ApiClient import ApiClient
from ru.hse.client.Client import Client


@pytest.mark.parametrize(
    "body", [None, "body|with|separators", 0, -(2**63), 2**63 - 1, 1.25]
)
def test_response_roundtrip(body):
    response = OperationResponse(OperationResponse.SUCCEED, body)

    restored = OperationResponse.from_string(response.to_result_string())

    assert restored.code == response.code
    assert restored.body == body
    assert type(restored.body) is type(body)


def test_nested_response_and_string_representation():
    inner = OperationResponse(OperationResponse.NO_MONEY, 2.5)
    outer = OperationResponse(OperationResponse.INCORRECT_RESPONSE, inner)

    restored = OperationResponse.from_string(outer.to_result_string())

    assert restored.code == OperationResponse.INCORRECT_RESPONSE
    assert restored.body.code == OperationResponse.NO_MONEY
    assert restored.body.body == 2.5
    assert str(outer) == "INCORRECT RESPONCE[NOT ENOUGH MONEYS ON BALANCE[2.5]]"


@pytest.mark.parametrize("text", ["broken", "0|9|unknown", "0|2|invalid", "0|1"])
def test_invalid_response_preserves_input(text):
    response = OperationResponse.from_string(text)

    assert response.code == OperationResponse.UNDEFINED_ERROR
    assert response.body == text


@pytest.mark.parametrize(
    "method, args, path, body",
    [
        (
            "withdraw",
            ("user", 1, 2.5),
            "/account/withdraw",
            {"login": "user", "session": 1, "amount": 2.5},
        ),
        (
            "deposit",
            ("user", 1, 2.5),
            "/account/deposit",
            {"login": "user", "session": 1, "amount": 2.5},
        ),
        (
            "get_balance",
            ("user", 1),
            "/account/balance",
            {"login": "user", "session": 1},
        ),
        (
            "register",
            ("user", "dummy"),
            "/register",
            {"login": "user", "password": "dummy"},
        ),
        ("login", ("user", "dummy"), "/login", {"login": "user", "password": "dummy"}),
        ("logout", ("user", 1), "/account/logout", {"login": "user", "session": 1}),
    ],
)
def test_http_contract_timeout_and_tls(method, args, path, body):
    client = ApiClient("https://example.test")
    with patch("ru.hse.client.ApiClient.requests.post") as post:
        post.return_value.text = "0"

        response = getattr(client, method)(*args)

        assert response.code == OperationResponse.SUCCEED
        post.assert_called_once_with(
            "https://example.test" + path,
            json=body,
            headers={"Content-Type": "application/json"},
            timeout=10,
        )


@pytest.mark.parametrize(
    "error, code",
    [
        (requests.ConnectionError("offline"), OperationResponse.CONNECTION_ERROR),
        (requests.Timeout("timeout"), OperationResponse.UNDEFINED_ERROR),
    ],
)
def test_http_errors_become_operation_responses(error, code):
    with patch("ru.hse.client.ApiClient.requests.post", side_effect=error):
        response = ApiClient("https://example.test").get_balance("user", 1)

    assert response.code == code


def test_ping_uses_one_argument_for_untrusted_host():
    host = "localhost; echo unexpected"
    executable = "/test-tools/ping"
    with (
        patch("ru.hse.client.ApiClient.shutil.which", return_value=executable),
        patch("ru.hse.client.ApiClient.subprocess.run") as run,
    ):
        run.return_value = SimpleNamespace(returncode=0)

        assert ApiClient("http://localhost:7000").ping(host, 1)
        run.assert_called_once_with(
            [executable, "-c", "1", host], timeout=10, check=False
        )


@pytest.mark.parametrize("host", ["", "-c", "--help"])
def test_ping_rejects_host_options(host):
    with (
        patch("ru.hse.client.ApiClient.shutil.which", return_value="/sbin/ping"),
        patch("ru.hse.client.ApiClient.subprocess.run") as run,
    ):
        assert not ApiClient("http://localhost:7000").ping(host, 1)
        run.assert_not_called()


def test_ping_retries_after_os_error():
    with (
        patch("ru.hse.client.ApiClient.shutil.which", return_value="/sbin/ping"),
        patch("ru.hse.client.ApiClient.subprocess.run") as run,
    ):
        run.side_effect = [OSError("temporary failure"), SimpleNamespace(returncode=0)]

        assert ApiClient("http://localhost:7000").ping("localhost", 2)
        assert run.call_count == 2


def test_client_exposes_account_manager():
    client = Client("https://example.test", None)

    assert client.get_account_manager() is client.account_manager


def test_unsupported_body_is_rejected():
    with pytest.raises(RuntimeError, match="Serialization error"):
        OperationResponse(0, object()).to_result_string()


def test_zero_session_register_and_logout():
    auth = create_autospec(IAuthorizationSource)
    data = create_autospec(IAccountDataSource)
    auth.register.return_value = OperationResponse(OperationResponse.SUCCEED, 0)
    auth.logout.return_value = OperationResponse(OperationResponse.SUCCEED)
    client = Client(auth, data)

    account = client.register("user", "dummy")

    assert account is not None
    assert account.active_session == 0
    assert client.logout(account)
    auth.logout.assert_called_once_with("user", 0)
