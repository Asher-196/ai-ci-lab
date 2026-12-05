from http.server import ThreadingHTTPServer
import json
import threading
import urllib.error
import urllib.request

from app.__main__ import OrderRequestHandler, main, summarize_orders


def test_summarize_orders():
    result = summarize_orders(["1,pen,10,1.50", "2,book,2,12.00"])
    assert result["grand_total"] == 39.0
    assert result["orders"][0]["total"] == 15.0
    assert result["orders"][1]["total"] == 24.0


def test_cli_default_output(capsys):
    exit_code = main([])
    assert exit_code == 0
    data = json.loads(capsys.readouterr().out)
    assert data["grand_total"] == 39.0
    assert len(data["orders"]) == 2


def test_cli_custom_lines(capsys):
    exit_code = main(["--line", "3,notebook,4,2.50"])
    assert exit_code == 0
    data = json.loads(capsys.readouterr().out)
    assert data["grand_total"] == 10.0


def test_cli_invalid_line_returns_error(capsys):
    exit_code = main(["--line", "bad,input"])
    assert exit_code == 1
    assert "Error:" in capsys.readouterr().err


def test_http_endpoints():
    server = ThreadingHTTPServer(("127.0.0.1", 0), OrderRequestHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/health") as resp:
            assert resp.status == 200
            assert json.loads(resp.read().decode("utf-8")) == {"status": "ok"}

        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/orders",
            data=json.dumps({"lines": ["1,pen,2,3.50"]}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert data["grand_total"] == 7.0

        bad_req = urllib.request.Request(
            f"http://127.0.0.1:{port}/orders",
            data=b"{invalid json",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            urllib.request.urlopen(bad_req)
            raise AssertionError("Expected HTTPError 400")
        except urllib.error.HTTPError as err:
            assert err.code == 400
    finally:
        server.shutdown()
        server.server_close()
