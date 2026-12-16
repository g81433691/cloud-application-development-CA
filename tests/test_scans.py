from fastapi.testclient import TestClient
from app.main import app


def random_string(length=8):
    import uuid
    return "deleteme-" + str(uuid.uuid4())[:length]


client = TestClient(app)
test_payload = {
    "name": random_string(),
    "version": "2.31.0",
}


# check if SwaggerUI is up and running (for FastAPI)
def test_docs():
    response = client.get("/docs")
    assert response.status_code == 200


# calling root
def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Use the RESTful API"}
    payload = response.json()
    assert "RESTful" in payload["message"]


# the API normalises names before storing them
def test_create_scan_normalises_name():
    response = client.post("/scans/", json={"name": "Reqeusts", "version": "1.0"})
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "reqeusts"
    assert data["verdict"] == "typosquat"

# CRUD operations: test sequence RCUD 


number_of_scans = 0
test_id = 0


def test_read_scans():
    # limit 1000 so the count is right even when app.db already has 100+ rows
    response = client.get("/scans/?limit=1000")
    assert response.status_code == 200
    global number_of_scans
    number_of_scans = len(response.json())


def test_create_scan():
    response = client.post("/scans/", json=test_payload)
    assert response.status_code == 200
    # Check response
    data = response.json()
    assert data["name"] == test_payload["name"]
    assert data["version"] == test_payload["version"]
    assert data["verdict"] == "ok"
    assert "id" in data
    global test_id
    test_id = data["id"]
    #
    # Was it successfully committed to the database?
    response = client.get("/scans/?limit=1000")
    assert len(response.json()) == number_of_scans + 1


def test_update_scan():
    # new payload
    test_payload["version"] = random_string()
    response = client.put(f"/scans/{test_id}", json=test_payload)
    assert response.status_code == 200
    # Retrieve & check the updated record
    response = client.get(f"/scans/{test_id}")
    data = response.json()
    assert data["name"] == test_payload["name"]
    assert data["version"] == test_payload["version"]


def test_search(keyword="deleteme-"):
    response = client.get(f"/search/{keyword}?limit=10")
    assert response.status_code == 200
    # Validate the IDs
    data = response.json()
    assert data
    list_ids = [(k["id"] > 0) for k in data]
    assert False not in list_ids


def test_delete_scan():
    response = client.delete(f"/scans/{test_id}")
    assert response.status_code == 200
    # Was it successfully deleted from the database?
    response = client.get("/scans/?limit=1000")
    assert len(response.json()) == number_of_scans


def test_scan_flags_known_vulnerability(monkeypatch):
    # this test proves the CVE path works by faking a vuln response
    from packagewarden import osv
    # *a **k just means "ignore whatever args get passed in" and return a fake vuln list
    monkeypatch.setattr(osv, "query", lambda *a, **k: ["GHSA-0000-0000-0000"])
    response = client.post("/scans/", json={"name": "requests", "version": "==2.19.1"})
    assert response.status_code == 200
    data = response.json()
    assert data["verdict"] == "vulnerable"
    # GHSA is GitHub's advisory ID format, it's what OSV returns
    assert data["vulns"] == ["GHSA-0000-0000-0000"]


def test_scan_unknown_package(monkeypatch):
    from packagewarden import pypi
    # the autouse fixture in conftest says "always exists"; this test says "never exists"
    monkeypatch.setattr(pypi, "package_exists", lambda *a, **k: False)
    response = client.post("/scans/", json={"name": "deleteme-no-such-package"})
    assert response.status_code == 200
    assert response.json()["verdict"] == "unknown"


def test_scan_osv_down_says_unknown(monkeypatch):
    # osv.query returns None when it could not reach the api
    # the app should say unknown, not ok, because it never got a real answer
    from packagewarden import osv
    monkeypatch.setattr(osv, "query", lambda *a, **k: None)
    response = client.post("/scans/", json={"name": "deleteme-osv-down", "version": "1.0"})
    assert response.status_code == 200
    data = response.json()
    assert data["verdict"] == "unknown"
    assert data["vulns"] == []
# validation tests- string lengths (too short, too long, missing)
def test_create_scan_rejects_empty_name():
    response = client.post("/scans/", json={"name": "", "version": "1.0"})
    assert response.status_code == 422


def test_create_scan_rejects_long_name():
    response = client.post("/scans/", json={"name": "a" * 101, "version": "1.0"})
    assert response.status_code == 422


def test_create_scan_rejects_long_version():
    response = client.post("/scans/", json={"name": "requests", "version": "1" * 51})
    assert response.status_code == 422


def test_create_scan_rejects_missing_name():
    response = client.post("/scans/", json={"version": "1.0"})
    assert response.status_code == 422


# 404 tests - corner cases where the scan doesn't exist
def test_read_missing_scan_404():
    assert client.get("/scans/999999").status_code == 404


def test_update_missing_scan_404():
    assert client.put("/scans/999999", json=test_payload).status_code == 404


def test_delete_missing_scan_404():
    assert client.delete("/scans/999999").status_code == 404
