import pytest
from packagewarden import osv, pypi


# this runs before every test automatically (aut ouse=True)
# it stubs out the network calls so tests don't need internet
@pytest.fixture(autouse=True)
def offline_packagewarden(monkeypatch):
    """No network in tests: pretend every package exists and is clean."""
    # monkeypatch replaces the real function with a fake one for the duration of the test
    # so package_exists always returns True and query always returns no vulns
    monkeypatch.setattr(pypi, "package_exists", lambda name, timeout=5.0: True)
    monkeypatch.setattr(osv, "query", lambda name, version=None, timeout=5.0: [])