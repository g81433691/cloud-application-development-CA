import httpx
from packagewarden import pypi
# 
def test_package_exists_returns_false_when_network_fails(monkeypatch):
    monkeypatch.undo()   # drop the autouse offline stub from conftest

    def fake_get(*args, **kwargs):
        raise httpx.ConnectError("no route to host")

    monkeypatch.setattr(httpx, "get", fake_get)
    assert pypi.package_exists("requests") is False