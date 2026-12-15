"""Offline unit tests for public API that tests/test_requests_html.py does not cover."""
import asyncio
import codecs

import pytest
import requests
from pyquery import PyQuery
from lxml.html import HtmlElement

import requests_html
from requests_html import (
    DEFAULT_ENCODING, DEFAULT_NEXT_SYMBOL, DEFAULT_USER_AGENT, HTML, AsyncHTMLSession, BaseParser,
    BaseSession, Element, HTMLResponse, MaxRetries, user_agent,
)

DOC = b"""<html><head><meta charset="iso-8859-1"><title>T</title></head>
<body><p id="a">Price: 10 USD</p><p id="b">Price: 25 USD</p><a href="/next">next</a></body></html>"""


def test_max_retries_keeps_message():
    err = MaxRetries("gave up")
    assert isinstance(err, Exception)
    assert err.message == "gave up"
    with pytest.raises(MaxRetries):
        raise err


def test_base_parser_encoding_from_meta_and_setter():
    html = HTML(html=DOC, url="https://example.org/a/b.html")
    assert isinstance(html, BaseParser)
    assert html.encoding == "cp1252"  # w3lib maps iso-8859-1 to its cp1252 superset
    html.encoding = "utf-8"
    assert html.encoding == "utf-8"


def test_base_parser_encoding_falls_back_to_default():
    html = HTML(html=b"<p>plain</p>")
    assert codecs.lookup(html.encoding).name == codecs.lookup(DEFAULT_ENCODING).name


def test_base_parser_pq_and_lxml():
    html = HTML(html=DOC)
    assert isinstance(html.pq, PyQuery)
    assert html.pq("#a").text() == "Price: 10 USD"
    assert isinstance(html.lxml, HtmlElement)
    assert html.lxml.xpath("//p/@id") == ["a", "b"]


def test_base_parser_search_all():
    html = HTML(html=DOC)
    assert [r[0] for r in html.search_all("Price: {} USD")] == ["10", "25"]


@pytest.mark.parametrize("url, doc, expected", [
    ("https://example.org/a/b.html", "<p>x</p>", "https://example.org/a/"),
    ("https://example.org/a/b.html", '<base href=" https://cdn.example.org/ "><p>x</p>', "https://cdn.example.org/"),
    ("https://example.org/a/b.html", '<base href=""><p>x</p>', "https://example.org/a/"),
])
def test_base_parser_base_url(url, doc, expected):
    assert HTML(html=doc, url=url).base_url == expected


def test_element_wraps_lxml_node():
    html = HTML(html=DOC, url="https://example.org/")
    el = html.find("#b", first=True)
    assert isinstance(el, Element)
    assert el.attrs == {"id": "b"}
    assert el.text == "Price: 25 USD"
    assert el.url == "https://example.org/"
    assert "Element 'p'" in repr(el)


def test_add_next_symbol_does_not_leak_between_documents():
    first, second = HTML(html=DOC), HTML(html=DOC)
    first.add_next_symbol("weiter")
    assert "weiter" in first.next_symbol
    assert "weiter" not in second.next_symbol
    assert "weiter" not in DEFAULT_NEXT_SYMBOL


def test_user_agent_default_and_styled(monkeypatch):
    assert user_agent() == DEFAULT_USER_AGENT

    class FakeUserAgent:
        def __getitem__(self, style):
            return f"{style}-agent"

    monkeypatch.setattr(requests_html, "useragent", FakeUserAgent())
    assert user_agent("firefox") == "firefox-agent"


def test_base_session_headers_and_hook():
    session = BaseSession(verify=False)
    assert session.headers["User-Agent"] == DEFAULT_USER_AGENT
    assert session.verify is False
    assert session.response_hook in session.hooks["response"]
    assert BaseSession(mock_browser=False).headers["User-Agent"].startswith("python-requests/")


def test_base_session_response_hook_sets_default_encoding():
    raw = requests.Response()
    raw._content = b"<p>hi</p>"
    raw.status_code = 200
    raw.url = "https://example.org/"
    raw.encoding = None
    r = BaseSession().response_hook(raw)
    assert isinstance(r, HTMLResponse)
    assert r.encoding == DEFAULT_ENCODING
    assert r.html.find("p", first=True).text == "hi"


def test_async_session_request_runs_in_thread_pool(monkeypatch):
    loop = asyncio.new_event_loop()
    try:
        session = AsyncHTMLSession(loop=loop)
        calls = []
        monkeypatch.setattr(requests.Session, "request", lambda self, *a, **kw: calls.append((a, kw)) or "ok")
        future = session.request("GET", "https://example.org/", timeout=3)
        assert isinstance(future, asyncio.Future)
        assert loop.run_until_complete(future) == "ok"
        assert calls == [(("GET", "https://example.org/"), {"timeout": 3})]
    finally:
        loop.close()
