import httpx
from pkgcheck import pypi
# 
def test_package_exists_returns_false_when_network_fails(monkeypatch):
    def fail(*args):
        raise httpx.ConnectError("no route to host")
    
    monkeypatch.setattr(httpx, "get", fail)
    assert pypi.package_exists("requests") is False
