# -*- coding: utf-8 -*-
"""Host/prefix handling for the live-metrics HTTP client.

--host accepts a comma-separated address list and .sock paths, and
--api-prefix prefixes every route (including /slots and /metrics). Both are
pure string rules, so they are tested without touching the network.
"""
import ui.live_stats as LS


def test_http_host_single():
    assert LS.http_host("127.0.0.1") == "127.0.0.1"
    assert LS.http_host("192.168.1.5") == "192.168.1.5"


def test_http_host_multi_address():
    assert LS.http_host("192.168.1.5,127.0.0.1") == "192.168.1.5"
    # wildcard binds accept loopback, same rule as the port probe
    assert LS.http_host("0.0.0.0,192.168.1.5") == "127.0.0.1"
    assert LS.http_host("192.168.1.5,0.0.0.0") == "192.168.1.5"


def test_http_host_unix_socket_only():
    assert LS.http_host("/tmp/llama.sock") is None
    assert LS.http_host("/tmp/a.sock, /tmp/b.sock") is None


def test_http_host_mixed_socket_and_tcp():
    assert LS.http_host("/tmp/llama.sock,127.0.0.1") == "127.0.0.1"


def test_url_host_brackets_ipv6():
    assert LS.url_host("::1") == "[::1]"
    assert LS.url_host("127.0.0.1") == "127.0.0.1"


class _FakeResponse:
    def __init__(self, body=b"llamacpp:prompt_tokens_total 1\n"):
        self._body = body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self, n=-1):
        return self._body


def test_fetch_url_applies_api_prefix(monkeypatch):
    seen = {}

    def fake_urlopen(url, timeout=None):
        seen["url"] = url
        return _FakeResponse()

    monkeypatch.setattr(LS.urllib.request, "urlopen", fake_urlopen)
    text, err = LS.fetch_url("127.0.0.1", 9931, "/slots", prefix="/api")
    assert err is None
    assert seen["url"] == "http://127.0.0.1:9931/api/slots"


def test_probe_metrics_applies_api_prefix(monkeypatch):
    seen = {}

    def fake_urlopen(url, timeout=None):
        seen["url"] = url
        return _FakeResponse()

    monkeypatch.setattr(LS.urllib.request, "urlopen", fake_urlopen)
    assert LS.probe_metrics("127.0.0.1", 9931, prefix="api") == "available"
    assert seen["url"] == "http://127.0.0.1:9931/api/metrics"


def test_worker_keeps_prefix():
    worker = LS.LiveStatsWorker("127.0.0.1", 9931, prefix="/api")
    assert worker._prefix == "/api"
