import http.client

import pytest

from core.config import normalize_db_url
from core.health import start_health_server


@pytest.mark.parametrize(
    "given, expected",
    [
        ("postgres://u:p@host/db?sslmode=require", "postgresql+psycopg2://u:p@host/db?sslmode=require"),
        ("postgresql://u:p@host/db", "postgresql+psycopg2://u:p@host/db"),
        ("postgresql+psycopg2://u:p@host/db", "postgresql+psycopg2://u:p@host/db"),
        ("sqlite:///data/vitd.db", "sqlite:///data/vitd.db"),
        ("  postgresql://u:p@h/d  ", "postgresql+psycopg2://u:p@h/d"),
    ],
)
def test_normalize_db_url(given, expected):
    assert normalize_db_url(given) == expected


def test_health_endpoint_answers_get_and_head():
    server = start_health_server(0, host="127.0.0.1")
    try:
        port = server.server_address[1]
        for method in ("GET", "HEAD"):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            conn.request(method, "/")
            resp = conn.getresponse()
            assert resp.status == 200
            if method == "GET":
                assert resp.read() == b"ok"
            conn.close()
    finally:
        server.shutdown()
        server.server_close()
