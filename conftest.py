import pytest
from api import start_api

@pytest.fixture
def api_url():
    server, url = start_api()
    yield url
    server.shutdown()
    server.server_close()

