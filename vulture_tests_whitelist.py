"""Names read dynamically by pytest and unittest.mock."""

from unittest.mock import Mock

from tests.ru.hse.client.TestServerClientSystem import TestServerClientSystem

# pytest discovers the autouse fixture by its marker.
TestServerClientSystem.server_for_tests

# Mock consumes these attributes when a configured method is called.
Mock.return_value
Mock.side_effect
